# ATEM Switcher SIMPL+ Modules

## Overview

These SIMPL+ modules provide control over Blackmagic Design ATEM switchers from Crestron control systems. Two versions are provided:

1. **ATEM_Switcher_Control.usp** - Basic module with essential controls
2. **ATEM_Switcher_Control_Enhanced.usp** - Full-featured module with transition control

## Supported ATEM Models

### Videohub TCP Protocol (Port 9977)
- ATEM Mini
- ATEM Mini Pro
- ATEM Mini Pro ISO
- ATEM Mini Extreme
- ATEM Mini Extreme ISO

### Videohub TCP Protocol (Port 9990) ⚠️ Different Port!
- ATEM Television Studio HD8
- ATEM Television Studio HD8 ISO
- ATEM Television Studio 4K8

**Important:** The Television Studio models use **port 9990**, not 9977!

### Which Module Should I Use?

| Your Switcher | Use Module | Port |
|---------------|------------|------|
| ATEM Mini (any) | ATEM_Switcher_Control.usp | 9977 |
| ATEM Television Studio HD8/4K8 | ATEM_TVStudio_4K8.usp | 9990 |

### Note on Legacy ATEM Models
Older ATEM models (original Television Studio, 1 M/E, 2 M/E, etc.) use a binary UDP protocol on port 9910. These modules generate command strings compatible with external protocol converters or TCP-to-UDP proxies.

---

## Module 1: ATEM_Switcher_Control (Basic)

### Inputs

| Name | Type | Description |
|------|------|-------------|
| Connect | Digital | Trigger to initialize connection |
| Set_Program | Digital | Set Program output to Program_Input value |
| Set_AUX1 | Digital | Set AUX 1 output to AUX1_Input value |
| Poll_Status | Digital | Request current status from switcher |
| Program_Input | Analog | Input number for Program (1-20) |
| AUX1_Input | Analog | Input number for AUX 1 (1-20) |
| MEBank | Analog | M/E Bank number (default 1) |
| Device_IP | String | IP address of ATEM (e.g., "192.168.1.100") |
| Password | String | Password if required |

### Outputs

| Name | Type | Description |
|------|------|-------------|
| Is_Connected | Digital | Connection status feedback |
| Command_Busy | Digital | Command processing indicator |
| Current_Program | Analog | Current Program input number |
| Current_AUX1 | Analog | Current AUX 1 input number |
| Last_Error | Analog | Error code (0=none) |
| Command_Out | String | Commands to send to ATEM |
| Status_Text | String | Human-readable status messages |

### Error Codes

| Code | Meaning |
|------|---------|
| 0 | No error |
| 1 | Invalid input number |
| 2 | Invalid AUX number |
| 3 | Invalid M/E bank |

---

## Module 2: ATEM_Switcher_Control_Enhanced (Full)

### Inputs

#### Digital Triggers
| Name | Description |
|------|-------------|
| Connect | Establish connection to ATEM |
| Disconnect | Close connection |
| Set_Program | Set Program output |
| Set_Preview | Set Preview output |
| Set_AUX1 | Set AUX 1 output |
| Set_AUX_N | Set AUX output (uses AUX_Number) |
| Cut | Execute cut transition |
| Auto_Transition | Execute auto transition |
| Poll_Status | Request status update |
| Request_Input_Names | Query input labels |

#### Analog Values
| Name | Range | Description |
|------|-------|-------------|
| Program_Input | 1-40 | Program input number |
| Preview_Input | 1-40 | Preview input number |
| AUX1_Input | 1-40 | AUX input number |
| AUX_Number | 1-6 | AUX output to control |
| MEBank | 1-4 | M/E Bank number |
| Protocol_Type | 1-2 | 1=Videohub TCP, 2=Binary UDP |

#### String Configuration
| Name | Description |
|------|-------------|
| Device_IP | IP address of ATEM switcher |
| Device_Name | Friendly name for status display |

### Outputs

#### Digital Status
| Name | Description |
|------|-------------|
| Is_Connected | Connection established |
| Command_Busy | Processing command |
| Is_Sending | Transmitting data |
| In_Transition | Transition in progress |

#### Analog Status
| Name | Description |
|------|-------------|
| Current_Program | Currently selected Program input |
| Current_Preview | Currently selected Preview input |
| Current_AUX1 | Currently selected AUX 1 input |
| Error_Code | Last error code |

#### String Data
| Name | Description |
|------|-------------|
| Command_Out | Command strings to ATEM |
| Status_Text | Status feedback messages |
| Input_Name | Input label/name |

### Error Codes

| Code | Constant | Meaning |
|------|----------|---------|
| 0 | ERR_NONE | No error |
| 1 | ERR_INVALID_INPUT | Input number out of range |
| 2 | ERR_INVALID_AUX | AUX number out of range |
| 3 | ERR_INVALID_ME | M/E bank out of range |
| 4 | ERR_NOT_CONNECTED | Not connected to switcher |

---

## Wiring in SIMPL Windows

### Basic Setup

```
[IP Client] --> [ATEM Module] --> [Buffer/Logic]
     |                |
   TCP 9977       Command_Out
   (or serial)    Status_Text
```

### Step-by-Step Configuration

1. **Add an IP Client**
   - IP ID: Assign unique ID
   - Address: ATEM IP address
   - Port: 9977 (for ATEM Mini)
   - Protocol: TCP

2. **Add the SIMPL+ Module**
   - Select the .usp file
   - Connect IP client's TX$ to module's Response_Buffer
   - Connect module's Command_Out to IP client's RX$

3. **Add Control Signals**
   - Buttons for Set_Program, Set_AUX1, etc.
   - Analog values for Program_Input, AUX1_Input
   - Text fields for Device_IP, Device_Name

4. **Add Feedback**
   - Connect Is_Connected to LED or visibility
   - Display Status_Text on touch panel
   - Show Current_Program, Current_AUX1 values

### Example SIMPL Program Structure

```
[TP Button: Program 1] --+--> [Serial Send: "1"] --> [Analog Value]
                          |                           |
                          +--> [Digital Pulse] --> [SIMPL+ Set_Program]
                                                      |
[TP Button: AUX1 Cam1] ----+--> [Serial Send: "1"] --+
                           |                          |
                           +--> [Digital Pulse] --> [SIMPL+ Set_AUX1]
```

---

## Command Protocol Details

### Videohub Protocol (ATEM Mini)

The modules generate commands in the Blackmagic Videohub protocol format:

```
VIDEO OUTPUT ROUTING:
<output> <input>

```

**Output Mapping:**
- Output 0 = Program (PGM)
- Output 1 = Preview (PVW)
- Output 2 = AUX 1
- Output 3 = AUX 2
- Output 4 = AUX 3
- ...etc

**Example Commands:**
```
Set Program to Input 3:
VIDEO OUTPUT ROUTING:
0 2

Set AUX 1 to Input 5:
VIDEO OUTPUT ROUTING:
2 4

```

### Protocol Preamble

On connection, the module sends:
```
PROTOCOL PREAMBLE:
Version: 2.12

```

---

## Usage Examples

### Example 1: Basic Program Switching

```
// In SIMPL+, when Set_Program is triggered:
Program_Input = 3;  // Select input 3
Push Set_Program;   // Execute the switch

// Module sends:
// VIDEO OUTPUT ROUTING:
// 0 2
//
```

### Example 2: AUX Output Control

```
// Set AUX 1 to Input 7
AUX1_Input = 7;
Push Set_AUX1;

// Module sends:
// VIDEO OUTPUT ROUTING:
// 2 6
//
```

### Example 3: Dynamic AUX Selection

```
// Control any AUX output
AUX_Number = 3;     // Target AUX 3
AUX1_Input = 4;     // Source Input 4
Push Set_AUX_N;     // Execute

// Module sends:
// VIDEO OUTPUT ROUTING:
// 4 3
//
```

---

## Troubleshooting

### Module won't connect
- Verify IP address is correct
- Check network connectivity (ping the ATEM)
- Ensure port 9977 is not blocked by firewall
- Verify ATEM Mini firmware is up to date

### Commands not executing
- Check Is_Connected feedback
- Verify Command_Out is connected to IP client
- Check Error_Code output for error details
- Monitor Status_Text for error messages

### Wrong input selected
- Remember: Protocol uses 0-based indexing internally
- Input 1 = index 0, Input 2 = index 1, etc.
- The module handles this conversion automatically

### Intermittent connection
- Check network stability
- Verify no other controllers are connected
- ATEM Mini supports only one TCP connection at a time

---

## Advanced Topics

### Multiple M/E Banks

For switchers with multiple M/E banks:
- Set MEBank input to desired bank (1-4)
- Commands will target the specified bank
- Program and Preview are per-bank

### Polling Status

To continuously monitor the switcher:
- Connect a periodic pulse (e.g., 1 second) to Poll_Status
- Or enable PollingEnabled internal variable
- Module will request current routing table

### Custom Protocol Extensions

To add support for other ATEM functions:
1. Add new input signals for triggers
2. Add new output signals for commands
3. Create new functions following the pattern:

```simplplus
FUNCTION MyNewCommand(INTEGER Param)
{
    MakeString(CmdBuffer, "MY COMMAND:\n%d\n\n", Param);
    Command_Out = CmdBuffer;
}
```

---

## File Reference

| File | Description |
|------|-------------|
| ATEM_Switcher_Control.usp | Basic control module for ATEM Mini (port 9977) |
| ATEM_Switcher_Control_Enhanced.usp | Full-featured module for ATEM Mini (port 9977) |
| ATEM_TVStudio_4K8.usp | Control module for ATEM Television Studio HD8/4K8 (port 9990) |
| ATEM_README.md | This documentation |

---

## Module 3: ATEM_TVStudio_4K8 (Television Studio Specific)

This module is specifically designed for the ATEM Television Studio HD8, HD8 ISO, and 4K8 models which use **port 9990** instead of 9977.

### Features
- 10 AUX outputs (4K8 has 10 SDI aux outputs)
- Dedicated buttons for AUX 1-4
- General AUX_N selector for all 10 auxes
- Program/Preview/Cut/Auto support

### Inputs

#### Digital Triggers
| Name | Description |
|------|-------------|
| Connect | Establish connection |
| Disconnect | Close connection |
| Set_Program | Set Program output |
| Set_Preview | Set Preview output |
| Set_AUX1 | Set AUX 1 |
| Set_AUX2 | Set AUX 2 |
| Set_AUX3 | Set AUX 3 |
| Set_AUX4 | Set AUX 4 |
| Set_AUX_N | Set AUX by AUX_Number |
| Cut | Cut transition |
| Auto_Transition | Auto transition |
| Poll_Status | Poll routing |

#### Analog Values
| Name | Range | Description |
|------|-------|-------------|
| Program_Input | 1-40 | Program input |
| Preview_Input | 1-40 | Preview input |
| AUX_Input | 1-40 | Source for AUX |
| AUX_Number | 1-10 | AUX output number |

### Output Mapping (TV Studio)

The Television Studio models have a different output structure:

| Output # | Function |
|----------|----------|
| 1 | Program (PGM) |
| 2 | Preview (PVW) |
| 3 | AUX 1 |
| 4 | AUX 2 |
| 5 | AUX 3 |
| 6 | AUX 4 |
| 7 | AUX 5 |
| 8 | AUX 6 |
| 9 | AUX 7 |
| 10 | AUX 8 |
| 11 | AUX 9 |
| 12 | AUX 10 |

### Wiring for 4K8

1. Add **IP Client**
   - IP ID: Unique ID
   - Address: 4K8 IP address
   - Port: **9990** (not 9977!)
   - Protocol: TCP

2. Add **SIMPL+ Module**
   - Select ATEM_TVStudio_4K8.usp
   - Connect as described in basic wiring

---

## Resources

- [Blackmagic ATEM SDK](https://www.blackmagicdesign.com/developer/products/atem)
- [ATEM Mini TCP Protocol Forum](https://forum.blackmagicdesign.com/viewtopic.php?f=12&t=123422)
- [OpenSwitcher Documentation](https://docs.openswitcher.org/)
- [Crestron SIMPL+ Reference](https://www.crestron.com/manuals)

---

## Revision History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-01-30 | Initial release |
| 2.0 | 2026-01-30 | Enhanced version with transition control |

---

*Generated for Mo - ATEM Switcher Control Project*
