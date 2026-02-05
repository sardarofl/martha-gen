#!/usr/bin/env python3
"""
ATEM TCP Proxy - Simple text-to-ATEM protocol translator

This proxy accepts TCP connections on port 8899 and translates
text commands to ATEM protocol commands using pyatem.

Requirements:
    pip install pyatem

Usage:
    # Run as TCP proxy for Crestron:
    python3 atem_tcp_proxy.py --atem-ip 192.168.1.100 --listen-port 8899
    
    # Test interactively (no Crestron needed):
    python3 atem_tcp_proxy.py --atem-ip 192.168.1.100 --test
    
    # Verbose mode (see all ATEM protocol traffic):
    python3 atem_tcp_proxy.py --atem-ip 192.168.1.100 -v

Protocol (text-based, newline-terminated):
    ProgramInput:0=5      - Set Program to input 5
    PreviewInput:0=3      - Set Preview to input 3
    AuxSourceInput:0=7    - Set AUX 1 to input 7
    AuxSourceInput:1=7    - Set AUX 2 to input 7
    performCutME:0=1      - Execute cut
    performAutoME:0=1     - Execute auto transition
    
Feedback is sent back to the client when ATEM reports changes.
"""

import argparse
import asyncio
import sys
import time
from typing import Optional

try:
    from pyatem.protocol import AtemProtocol
    from pyatem.command import ProgramInputCommand, PreviewInputCommand, AuxSourceInputCommand
    from pyatem.command import CutCommand, AutoCommand
except ImportError:
    print("ERROR: pyatem not installed. Run: pip install pyatem")
    sys.exit(1)


class AtemTCPProxy:
    def __init__(self, atem_ip: str, listen_host: str = "0.0.0.0", listen_port: int = 8899, verbose: bool = False):
        self.atem_ip = atem_ip
        self.listen_host = listen_host
        self.listen_port = listen_port
        self.verbose = verbose
        self.atem: Optional[AtemProtocol] = None
        self.clients = set()
        self.loop = asyncio.get_event_loop()
        self.connected_to_atem = False
        self.last_atem_contact = 0
        
    async def start(self):
        """Start the proxy server"""
        # Connect to ATEM
        print(f"Connecting to ATEM at {self.atem_ip}...")
        self.atem = AtemProtocol(self.atem_ip)
        self.atem.on("change", self.on_atem_change)
        self.atem.connect()
        
        # Start ATEM loop in background
        self.loop.create_task(self.atem_loop())
        
        # Start connection monitor
        self.loop.create_task(self.connection_monitor())
        
        # Wait a moment for initial connection
        await asyncio.sleep(2)
        
        if not self.connected_to_atem:
            print("⚠ WARNING: No response from ATEM yet. Check IP address and network.")
            print(f"   Make sure {self.atem_ip} is the correct IP of your ATEM.")
        
        # Start TCP server
        server = await asyncio.start_server(
            self.handle_client,
            self.listen_host,
            self.listen_port
        )
        
        print(f"✓ TCP Proxy listening on {self.listen_host}:{self.listen_port}")
        print(f"✓ Connect Crestron TCP/IP Client to this address")
        print("")
        print("Commands you can send:")
        print("  ProgramInput:0=5     - Set Program to input 5")
        print("  PreviewInput:0=3     - Set Preview to input 3")
        print("  AuxSourceInput:0=7   - Set AUX 1 to input 7")
        print("  performCutME:0=1     - Execute cut")
        print("  performAutoME:0=1    - Execute auto transition")
        print("")
        print("Press Ctrl+C to stop")
        print("")
        
        async with server:
            await server.serve_forever()
    
    async def atem_loop(self):
        """Keep ATEM connection alive"""
        while True:
            try:
                self.atem.loop()
            except Exception as e:
                print(f"ATEM error: {e}")
            await asyncio.sleep(0.01)  # 100Hz update rate
    
    async def connection_monitor(self):
        """Monitor ATEM connection health"""
        await asyncio.sleep(5)  # Give initial connection time
        
        while True:
            await asyncio.sleep(10)  # Check every 10 seconds
            
            if not self.connected_to_atem:
                print("⚠ WARNING: Still no response from ATEM!")
                print(f"  - Check that ATEM IP ({self.atem_ip}) is correct")
                print(f"  - Check network connectivity (ping {self.atem_ip})")
                print(f"  - Check ATEM is powered on and networked")
            else:
                # Check last contact time
                idle_time = time.time() - self.last_atem_contact
                if idle_time > 30:
                    print(f"⚠ No data from ATEM for {int(idle_time)} seconds")
                    print(f"  Connection may be stale")
    
    async def test_mode(self):
        """Interactive test mode - type commands directly"""
        print("\n" + "="*60)
        print("INTERACTIVE TEST MODE")
        print("="*60)
        print("Type commands and press Enter:")
        print("Examples:")
        print("  ProgramInput:0=1")
        print("  ProgramInput:0=2")
        print("  PreviewInput:0=3")
        print("  performCutME:0=1")
        print("  performAutoME:0=1")
        print("  quit")
        print("="*60 + "\n")
        
        # Create a fake writer for test mode
        class TestWriter:
            def write(self, data):
                print(f"[Feedback] {data.decode().strip()}")
            def drain(self):
                return asyncio.Future()
            def get_extra_info(self, name):
                return ("test", 0)
            def close(self):
                pass
            async def wait_closed(self):
                pass
        
        test_writer = TestWriter()
        self.clients.add(test_writer)
        
        while True:
            try:
                line = await self.loop.run_in_executor(None, input, "ATEM> ")
                line = line.strip()
                
                if line.lower() in ("quit", "exit", "q"):
                    print("Exiting test mode...")
                    break
                
                if not line:
                    continue
                
                print(f"[Sending] {line}")
                response = await self.parse_command(line)
                if response:
                    print(f"[Response] {response}")
                    
            except EOFError:
                break
            except KeyboardInterrupt:
                break
        
        self.clients.discard(test_writer)
    
    def on_atem_change(self, fieldname, field):
        """Handle ATEM state changes and forward to TCP clients"""
        message = None
        
        # Track connection status
        if not self.connected_to_atem:
            self.connected_to_atem = True
            self.last_atem_contact = time.time()
            print(f"✓ Connected to ATEM! Received first data.")
            if self.verbose:
                print(f"  Field: {fieldname}")
        
        self.last_atem_contact = time.time()
        
        if fieldname == "program-bus-input":
            # Format: ProgramInput:me_index=source
            message = f"ProgramInput:{field.index}={field.source}\n"
            print(f"[ATEM] Program (ME{field.index}): Input {field.source}")
            
        elif fieldname == "preview-bus-input":
            message = f"PreviewInput:{field.index}={field.source}\n"
            print(f"[ATEM] Preview (ME{field.index}): Input {field.source}")
            
        elif fieldname == "aux-output":
            # AUX feedback
            message = f"AuxSourceInput:{field.index}={field.source}\n"
            print(f"[ATEM] AUX {field.index + 1}: Input {field.source}")
            
        elif fieldname == "transition-position":
            # Transition state
            if field.in_transition:
                message = "InTransition:0=1\n"
                print(f"[ATEM] Transition: ACTIVE")
            else:
                message = "InTransition:0=0\n"
                print(f"[ATEM] Transition: IDLE")
        elif self.verbose:
            # Print other fields in verbose mode
            print(f"[ATEM] {fieldname}: {field}")
        
        if message:
            # Send to all connected clients
            for client in self.clients.copy():
                try:
                    client.write(message.encode())
                except Exception as e:
                    if self.verbose:
                        print(f"Error sending to client: {e}")
                    self.clients.discard(client)
    
    async def handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        """Handle a TCP client connection"""
        addr = writer.get_extra_info('peername')
        print(f"Client connected from {addr}")
        self.clients.add(writer)
        
        # Send welcome message
        writer.write(b"ATEM TCP Proxy - OK\n")
        await writer.drain()
        
        try:
            while True:
                # Read line from client
                data = await reader.readline()
                if not data:
                    break
                
                line = data.decode().strip()
                if not line:
                    continue
                
                print(f"RX from {addr}: {line}")
                
                # Parse and execute command
                response = await self.parse_command(line)
                if response:
                    writer.write(f"{response}\n".encode())
                    await writer.drain()
                    
        except asyncio.CancelledError:
            pass
        except Exception as e:
            print(f"Client error: {e}")
        finally:
            print(f"Client disconnected: {addr}")
            self.clients.discard(writer)
            writer.close()
            await writer.wait_closed()
    
    async def parse_command(self, line: str) -> Optional[str]:
        """Parse a text command and send to ATEM"""
        try:
            # Parse format: CommandName:index=value
            if "=" in line:
                cmd_part, value_str = line.split("=", 1)
                value = int(value_str)
                
                if ":" in cmd_part:
                    cmd_name, idx_str = cmd_part.split(":", 1)
                    idx = int(idx_str)
                else:
                    cmd_name = cmd_part
                    idx = 0
            else:
                # No value - treat as trigger command
                if ":" in line:
                    cmd_name, idx_str = line.split(":", 1)
                    idx = int(idx_str)
                else:
                    cmd_name = line
                    idx = 0
                value = 1  # Default trigger value
            
            cmd_name = cmd_name.strip()
            
            # Execute command
            if cmd_name == "ProgramInput":
                self.atem.send_commands([ProgramInputCommand(index=idx, source=value)])
                return "ACK"
                
            elif cmd_name == "PreviewInput":
                self.atem.send_commands([PreviewInputCommand(index=idx, source=value)])
                return "ACK"
                
            elif cmd_name == "AuxSourceInput":
                self.atem.send_commands([AuxSourceInputCommand(index=idx, source=value)])
                return "ACK"
                
            elif cmd_name == "performCutME":
                self.atem.send_commands([CutCommand(index=idx)])
                return "ACK"
                
            elif cmd_name == "performAutoME":
                self.atem.send_commands([AutoCommand(index=idx)])
                return "ACK"
                
            else:
                return f"NACK: Unknown command '{cmd_name}'"
                
        except Exception as e:
            print(f"Command error: {e}")
            return f"NACK: {str(e)}"


async def run_proxy(args):
    """Run the proxy server"""
    proxy = AtemTCPProxy(
        atem_ip=args.atem_ip,
        listen_host=args.listen_host,
        listen_port=args.listen_port,
        verbose=args.verbose
    )
    
    # Start the server
    server_task = asyncio.create_task(proxy.start())
    
    # Wait a bit for connection
    await asyncio.sleep(2)
    
    if args.test:
        # Run interactive test mode
        await proxy.test_mode()
    else:
        # Just run the server
        await server_task


def validate_ip(ip: str) -> bool:
    """Basic IP validation"""
    parts = ip.split('.')
    if len(parts) != 4:
        return False
    try:
        for part in parts:
            num = int(part)
            if num < 0 or num > 255:
                return False
        return True
    except ValueError:
        return False


def main():
    parser = argparse.ArgumentParser(description="ATEM TCP Proxy for Crestron")
    parser.add_argument("--atem-ip", required=True, help="IP address of ATEM switcher (e.g., 192.168.1.100)")
    parser.add_argument("--listen-host", default="0.0.0.0", help="Host to listen on (default: 0.0.0.0)")
    parser.add_argument("--listen-port", type=int, default=8899, help="Port to listen on (default: 8899)")
    parser.add_argument("--test", action="store_true", help="Interactive test mode (no Crestron needed)")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output (show all ATEM protocol traffic)")
    
    args = parser.parse_args()
    
    # Validate ATEM IP
    if not validate_ip(args.atem_ip):
        print(f"ERROR: Invalid IP address: {args.atem_ip}")
        print("Please provide a valid IP address like: 192.168.1.100")
        sys.exit(1)
    
    print("="*60)
    print("ATEM TCP Proxy")
    print("="*60)
    print(f"ATEM IP: {args.atem_ip}")
    print(f"Listen: {args.listen_host}:{args.listen_port}")
    print(f"Mode: {'TEST (interactive)' if args.test else 'PROXY (Crestron)'}")
    print(f"Verbose: {'Yes' if args.verbose else 'No'}")
    print("="*60)
    
    try:
        asyncio.run(run_proxy(args))
    except KeyboardInterrupt:
        print("\n\nShutting down...")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
