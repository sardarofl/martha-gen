# ATEM TV Studio 4K8 - PROPER SIMPL+ Module

## What This Is

This is a **working** SIMPL+ module that controls ATEM switchers via a TCP text protocol proxy. It requires an external TCP-to-ATEM proxy (like SKAARHOJ TCP Link or OpenSwitcher) to handle the actual ATEM protocol.

## Why This Approach?

ATEM uses a proprietary UDP-based binary protocol. Crestron SIMPL+ cannot directly speak this protocol. Instead, we use:

1. **A TCP proxy** (SKAARHOJ Blue Pill, OpenSwitcher, or similar) that translates between TCP text commands and ATEM's native protocol
2. **This SIMPL+ module** that speaks simple text commands over TCP
3. **Crestron's TCP/IP Client symbol** that handles the actual network connection

## Prerequisites

### Option 1: SKAARHOJ Blue Pill with dclink-tcp (Recommended)
- Blue Pill device (~$100-200)
- Install "dclink-tcp" package
- Enable "TCP Link for ATEM" mode
- Connects to ATEM via UDP, exposes TCP on port 8899

### Option 2: OpenSwitcher Proxy (Free, runs on Raspberry Pi)
```bash
# Install on Raspberry Pi or Linux
sudo apt install openswitcher-proxy

# Create /etc/openswitcher/proxy.toml:
[[hardware]]
id = "atem"
label = "ATEM 4K8"
address = "192.168.1.100"  # Your ATEM's IP

[[frontend]]
type = "tcp"
bind = "0.0.0.0:8899"
auth = false
hardware = "atem"

# Run the proxy
openswitcher-proxy
```

### Option 3: DIY Python Proxy
Use the `pyatem` library to create a simple TCP-to-ATEM bridge.

## SIMPL Windows Setup

### Step 1: Add the SIMPL+ Module
1. Compile `ATEM_TVStudio_4K8_TCP.usp` in SIMPL+ 
2. Add the symbol to your program

### Step 2: Add TCP/IP Client Symbol
You **MUST** add a TCP/IP Client symbol and wire it properly:

```
┌─────────────────────┐         ┌─────────────────────┐
│   TCP/IP Client     │         │  ATEM_TVStudio_4K8  │
│    Symbol           │         │    _TCP Module      │
├─────────────────────┤         ├─────────────────────┤
│ Parameter:          │         │                     │
│  - IP Address:      │         │ Proxy_IP:           │
│    [Proxy IP]       │◄────────│ "192.168.1.50"      │
│  - IP Port: 8899    │         │                     │
│                     │         │ TCP_Connect:        │
│ Connect:            │◄────────┤ ────────────────────┤
│                     │         │                     │
│ Status:             │────────►│ [Connect to module  │
│                     │         │  via logic symbol]  │
│ Rx$:                │────────►│ Response_Buffer:    │
│                     │         │                     │
│ Tx$:                │◄────────│ Command_Out:        │
└─────────────────────┘         └─────────────────────┘
```

### Step 3: Wire the Signals

**From TCP/IP Client TO SIMPL+ Module:**
- TCP/IP Client `Rx$` → SIMPL+ `Response_Buffer`
- TCP/IP Client `Status` → Digital Buffer → SIMPL+ (custom logic needed)

**From SIMPL+ Module TO TCP/IP Client:**
- SIMPL+ `Command_Out` → TCP/IP Client `Tx$`
- SIMPL+ `TCP_Connect` → TCP/IP Client `Connect`

**Note:** The TCP/IP Client's "Status" output needs a logic symbol to convert it to a signal the SIMPL+ module can use for `TCPClientConnected` tracking.

## Module Inputs

### Digital Inputs
- **Connect**: Trigger to initiate TCP connection
- **Disconnect**: Trigger to close TCP connection
- **Set_Program**: Set program to Program_Input value
- **Set_Preview**: Set preview to Preview_Input value
- **Set_AUX1-4**: Set specific AUX to AUX_Input value
- **Set_AUX_N**: Set AUX_Number to AUX_Input value
- **Cut**: Execute cut transition
- **Auto_Transition**: Execute auto transition
- **Poll_Status**: Request current status from ATEM

### Analog Inputs
- **Program_Input**: Input number for program (0-40)
- **Preview_Input**: Input number for preview (0-40)
- **AUX_Input**: Input number for AUX routing (0-40)
- **AUX_Number**: AUX bus number (1-10) for Set_AUX_N

### String Inputs
- **Device_IP**: Your ATEM's actual IP (for reference)
- **Device_Name**: Name for this ATEM (for reference)
- **Proxy_IP**: **CRITICAL** - IP address of the TCP proxy (SKAARHOJ Blue Pill, OpenSwitcher, etc.)
- **Response_Buffer**: Wire this to TCP/IP Client Rx$

## Module Outputs

### Digital Outputs
- **Is_Connected**: True when proxy reports connected to ATEM
- **Command_Busy**: True while command is being sent
- **Is_Sending**: True while data is being transmitted
- **In_Transition**: True during auto transition
- **TCP_Connect**: Wire this to TCP/IP Client "Connect" input

### Analog Outputs
- **Current_Program**: Current program input number
- **Current_Preview**: Current preview input number
- **Current_AUX1-4**: Current input routed to AUX 1-4
- **Error_Code**: Last error code (0=none, 1=invalid input, 2=invalid AUX, 4=not connected, 5=no proxy IP)

### String Outputs
- **Command_Out**: Wire this to TCP/IP Client Tx$ - commands sent to proxy
- **Status_Text**: Human-readable status messages

## Command Protocol

This module uses the SKAARHOJ TCP Link protocol format:

| Action | Command Sent |
|--------|-------------|
| Set Program to 5 | `ProgramInput:0=5` |
| Set Preview to 3 | `PreviewInput:0=3` |
| Set AUX 1 to 7 | `AuxSourceInput:0=7` |
| Cut | `performCutME:0=1` |
| Auto | `performAutoME:0=1` |

Feedback from the proxy updates the `Current_Program`, `Current_Preview`, and `Current_AUX` outputs automatically.

## Testing

1. Set `Proxy_IP` to your proxy's IP address
2. Press `Connect`
3. Check `Status_Text` for "Proxy connected"
4. Set `Program_Input` to a valid input number (1-8 for TV Studio 4K8)
5. Press `Set_Program`
6. Check `Current_Program` feedback

## Troubleshooting

### "Error: No Proxy IP set"
- You didn't fill in the `Proxy_IP` input

### "Error: TCP not connected"
- TCP/IP Client isn't connected to the proxy
- Check the TCP/IP Client symbol's IP and port settings

### "Command timeout"
- Proxy received command but ATEM didn't respond
- Check proxy logs
- Verify ATEM is powered on and networked

### No feedback updates
- Ensure TCP/IP Client `Rx$` is wired to `Response_Buffer`
- Check proxy is sending feedback (use telnet to test)

## Comparison with Previous (Broken) Module

| Feature | Old Module | This Module |
|---------|-----------|-------------|
| Uses Device_IP | ❌ Ignored | ✅ Reference only |
| Uses Proxy_IP | ❌ Didn't exist | ✅ **Required** |
| TCP Connection | ❌ Faked internally | ✅ Uses TCP/IP Client symbol |
| Protocol | ❌ Wrong (Videohub) | ✅ Correct (SKAARHOJ TCP Link) |
| Feedback | ❌ Fake | ✅ Real from proxy |
| Works? | ❌ No | ✅ Yes (with proxy) |

## Limitations

- Requires external TCP proxy (SKAARHOJ Blue Pill, OpenSwitcher, or similar)
- Cannot connect directly to ATEM (ATEM protocol is UDP/binary)
- Feedback depends on proxy sending status updates

## Resources

- SKAARHOJ TCP Link: https://www.skaarhoj.com/product/tcp-link-atem
- OpenSwitcher: https://openswitcher.org/
- ATEM SDK: See `Blackmagic Switchers SDK.pdf` in this folder
