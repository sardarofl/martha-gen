# Testing the ATEM Proxy Script

## Install Requirements

```bash
pip install pyatem
```

## Test Mode (Interactive)

This lets you type commands directly without Crestron:

```bash
# Replace with your ATEM's actual IP address!
python3 atem_tcp_proxy.py --atem-ip 192.168.1.100 --test
```

You said your ATEM is at `192.168.` - you need the **full** IP address like `192.168.1.100` or `192.168.0.50`.

## What You'll See

```
============================================================
ATEM TCP Proxy
============================================================
ATEM IP: 192.168.1.100
Listen: 0.0.0.0:8899
Mode: TEST (interactive)
Verbose: No
============================================================
Connecting to ATEM at 192.168.1.100...
✓ Connected to ATEM! Received first data.
✓ TCP Proxy listening on 0.0.0.0:8899
✓ Connect Crestron TCP/IP Client to this address

Commands you can send:
  ProgramInput:0=5     - Set Program to input 5
  PreviewInput:0=3     - Set Preview to input 3
  AuxSourceInput:0=7   - Set AUX 1 to input 7
  performCutME:0=1     - Execute cut
  performAutoME:0=1    - Execute auto transition

Press Ctrl+C to stop


============================================================
INTERACTIVE TEST MODE
============================================================
Type commands and press Enter:
Examples:
  ProgramInput:0=1
  ProgramInput:0=2
  PreviewInput:0=3
  performCutME:0=1
  performAutoME:0=1
  quit
============================================================

ATEM> ProgramInput:0=1
[Sending] ProgramInput:0=1
[Response] ACK
[ATEM] Program (ME0): Input 1
[Feedback] ProgramInput:0=1

ATEM> ProgramInput:0=2
[Sending] ProgramInput:0=2
[Response] ACK
[ATEM] Program (ME0): Input 2
[Feedback] ProgramInput:0=2

ATEM> performCutME:0=1
[Sending] performCutME:0=1
[Response] ACK
[ATEM] Transition: ACTIVE
[Feedback] InTransition:0=1
[ATEM] Transition: IDLE
[Feedback] InTransition:0=0

ATEM> quit
Exiting test mode...
```

## Troubleshooting

### "ERROR: Invalid IP address"
You didn't give a complete IP address. Instead of `192.168.` use the full address like `192.168.1.100`.

### "WARNING: No response from ATEM yet"
- Check the ATEM is powered on
- Check the IP address is correct (find it in ATEM Software Control)
- Try pinging the ATEM: `ping 192.168.1.100`
- Check firewall settings

### "No module named 'pyatem'"
Run: `pip install pyatem`

### Commands say "ACK" but ATEM doesn't change
- Check you're using valid input numbers (1-8 for TV Studio 4K8)
- Check the ATEM isn't locked or in a different mode
- Try verbose mode: `python3 atem_tcp_proxy.py --atem-ip 192.168.1.100 --test -v`

## Verbose Mode

See ALL the ATEM protocol data:

```bash
python3 atem_tcp_proxy.py --atem-ip 192.168.1.100 --test -v
```

## Find Your ATEM's IP

1. Open **ATEM Software Control**
2. Click the **Settings** (gear) icon
3. Look for "Network" or check the connection window
4. The IP will be displayed there

Or check your router's DHCP client list for "ATEM" or "Blackmagic".

## Once Testing Works

When the test mode works, run it without `--test` for Crestron:

```bash
python3 atem_tcp_proxy.py --atem-ip 192.168.1.100
```

Then set your SIMPL+ module's `Proxy_IP` to the computer running this script.
