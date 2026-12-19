import re

USB_DETECTION_SOURCE = (
    "https://support.arduino.cc/hc/en-us/articles/"
    "4412955149586-If-your-board-is-not-detected-by-Arduino-IDE"
)
UNKNOWN_DEVICE_SOURCE = (
    "https://support.arduino.cc/hc/en-us/articles/"
    "4411209176722-If-Arduino-UNO-Rev3-or-earlier-or-Mega-is-not-recognized-by-the-computer"
)
USB_FIRMWARE_SOURCE = (
    "https://support.arduino.cc/hc/en-us/articles/"
    "4408887452434-Flash-the-USB-to-serial-firmware-for-UNO-Rev3-and-earlier-and-Mega-boards"
)
IDE_BOARD_PORT_SOURCE = (
    "https://docs.arduino.cc/software/ide-v2/tutorials/"
    "getting-started/ide-v2-uploading-a-sketch"
)

VALID_OPERATING_SYSTEMS = {"Windows", "macOS", "Linux"}
VALID_POWER_ANSWERS = {"Yes", "No", "I don't know"}
VALID_VISIBILITY_ANSWERS = {"Yes", "Unknown USB device", "No", "I don't know"}
VALID_IDE_ANSWERS = {"Yes", "No", "I don't know"}
VALID_SELECTION_ANSWERS = {"Yes", "No", "I don't know"}

def make_recommendation(text, source):
    return {"text": text, "source": source}

def make_result(branch_id, diagnosis, recommendations, follow_up_question=None, status="needs_follow_up"):
    return {
        "branch_id": branch_id,
        "diagnosis": diagnosis,
        "recommendations": recommendations,
        "follow_up_question": follow_up_question,
        "status": status,
    }

def get_operating_system_instructions(operating_system):
    instructions = {
        "Windows": (
            "open Device Manager. check 'Ports (COM & LPT)' "
            "and 'Other devices'. look for Arduino Uno or "
            "an unknown USB device."
        ),
        "macOS": (
            "open System Information and select Hardware > USB. "
            "look for Arduino Uno or a newly connected USB device."
        ),
        "Linux": (
            "check the USB device list using a system device manager. "
            "you can also inspect the available serial devices."
        ),
    }
    return instructions.get(
        operating_system,
        "check the USB devices detected by your operating system.",
    )

def analyze_usb_answers(answers):
    answers = answers or {}

    operating_system = answers.get("operating_system")
    power_led = answers.get("power_led")
    port_visibility = answers.get("port_visibility")
    ide_port = answers.get("ide_port")
    port_selected = answers.get("port_selected")

    if operating_system not in VALID_OPERATING_SYSTEMS:
        return make_result(
            "INCOMPLETE_ANSWERS",
            "the operating system has not been identified.",
            [
                make_recommendation(
                    "identify whether the computer is running Windows, macOS, or Linux.",
                    USB_DETECTION_SOURCE,
                )
            ],
            "which operating system are you using?",
        )

    if power_led not in VALID_POWER_ANSWERS:
        return make_result(
            "INCOMPLETE_ANSWERS",
            "the Arduino Uno R3 power indicator has not been checked.",
            [
                make_recommendation(
                    "connect the Arduino Uno R3 via USB and inspect the ON power LED.",
                    USB_DETECTION_SOURCE,
                )
            ],
            "is the ON power LED illuminated?",
        )

    if port_visibility not in VALID_VISIBILITY_ANSWERS:
        return make_result(
            "INCOMPLETE_ANSWERS",
            "computer USB device detection has not been checked.",
            [
                make_recommendation(
                    get_operating_system_instructions(operating_system),
                    USB_DETECTION_SOURCE,
                )
            ],
            "does your computer detect Arduino Uno, show an unknown USB device, or show no device?",
        )

    if ide_port is not None and ide_port not in VALID_IDE_ANSWERS:
        return make_result(
            "INVALID_ANSWERS",
            "the Arduino IDE port answer is invalid.",
            [],
            "does Arduino IDE display an available port?",
        )

    if port_selected is not None and port_selected not in VALID_SELECTION_ANSWERS:
        return make_result(
            "INVALID_ANSWERS",
            "the port selection answer is invalid.",
            [],
            "have you selected Arduino Uno and its port?",
        )

    if port_visibility == "Unknown USB device":
        recommendations = [
            make_recommendation(
                "disconnect and reconnect Arduino Uno R3. "
                "check whether the same unknown USB device "
                "disappears and reappears.",
                USB_DETECTION_SOURCE,
            ),
            make_recommendation(
                "try a known working USB data cable and connect "
                "the board directly to the computer, without a USB hub.",
                USB_DETECTION_SOURCE,
            ),
            make_recommendation(
                "check the exact device name displayed by your operating system.",
                UNKNOWN_DEVICE_SOURCE,
            ),
        ]

        if power_led == "No":
            recommendations.append(
                make_recommendation(
                    "because the ON LED is not illuminated, "
                    "check the cable, USB port, and board power "
                    "connection before attempting firmware recovery.",
                    USB_DETECTION_SOURCE,
                )
            )

        recommendations.append(
            make_recommendation(
                "if the device is identified as unknown device, "
                "composite device, ATmega16U2 DFU, or ATmega8U2 DFU, "
                "consult the official UNO Rev3 USB-to-serial firmware "
                "recovery instructions. confirm the device identity "
                "before attempting firmware recovery.",
                USB_FIRMWARE_SOURCE,
            )
        )

        if ide_port == "Yes":
            recommendations.append(
                make_recommendation(
                    "verify that the port shown in Arduino IDE "
                    "belongs to the Arduino Uno R3. disconnect the Uno "
                    "and check whether that port disappears.",
                    IDE_BOARD_PORT_SOURCE,
                )
            )

        diagnosis = (
            "the computer detects a USB device but does not identify "
            "it as the Arduino Uno R3. the exact device identity "
            "must be checked before determining the cause."
        )
        if power_led == "No":
            diagnosis += " the ON power LED is also reported as off."

        return make_result(
            "USB_UNKNOWN_DEVICE",
            diagnosis,
            recommendations,
            "what exact device name does your operating system display for the connected board?",
        )

    if port_visibility == "No" and ide_port == "Yes":
        return make_result(
            "ANSWER_CONFLICT",
            (
                "the computer is reported not to detect the board, "
                "but Arduino IDE is reported to display a port. "
                "it is not yet clear whether this port belongs "
                "to the Arduino Uno R3."
            ),
            [
                make_recommendation(
                    "disconnect Arduino Uno R3 and check whether "
                    "the port disappears from Arduino IDE.",
                    IDE_BOARD_PORT_SOURCE,
                )
            ],
            "does the same port disappear when you disconnect the Arduino Uno R3?",
        )

    if port_visibility == "No":
        if power_led == "No":
            branch_id = "USB_POWER_ISSUE"
            diagnosis = (
                "the ON power LED is off and the computer does not "
                "detect a USB device. a USB connection or power "
                "supply problem is possible."
            )
        else:
            branch_id = "USB_DEVICE_NOT_DETECTED"
            diagnosis = (
                "the computer does not appear to detect the "
                "Arduino Uno R3 as a USB device. the USB data "
                "connection should be checked."
            )

        recommendations = [
            make_recommendation(
                "disconnect and reconnect the Arduino Uno R3.",
                USB_DETECTION_SOURCE,
            ),
            make_recommendation(
                "use a USB cable that supports data transfer. "
                "try another known working cable.",
                USB_DETECTION_SOURCE,
            ),
            make_recommendation(
                "connect the board directly to the computer "
                "instead of using a USB hub.",
                USB_DETECTION_SOURCE,
            ),
            make_recommendation(
                "try another USB port on the computer.",
                USB_DETECTION_SOURCE,
            ),
            make_recommendation(
                "disconnect jumper wires and other external "
                "connections from the board before testing again.",
                USB_DETECTION_SOURCE,
            ),
            make_recommendation(
                get_operating_system_instructions(operating_system),
                USB_DETECTION_SOURCE,
            ),
        ]
        return make_result(
            branch_id,
            diagnosis,
            recommendations,
            "after these checks, does your computer detect the Arduino Uno R3?",
        )

    if port_visibility == "I don't know":
        if power_led == "No":
            branch_id = "USB_POWER_AND_DETECTION_UNKNOWN"
            diagnosis = (
                "the ON power LED is reported as off, and computer "
                "USB detection has not been confirmed."
            )
        else:
            branch_id = "OS_DETECTION_UNKNOWN"
            diagnosis = (
                "the computer's ability to detect Arduino Uno R3 "
                "has not yet been confirmed."
            )
        return make_result(
            branch_id,
            diagnosis,
            [
                make_recommendation(
                    get_operating_system_instructions(operating_system),
                    USB_DETECTION_SOURCE,
                ),
                make_recommendation(
                    "disconnect and reconnect Arduino Uno R3. "
                    "check whether a new USB device appears.",
                    USB_DETECTION_SOURCE,
                ),
            ],
            "after checking the USB device list, does the computer show Arduino Uno R3, an unknown device, or no device?",
        )

    if power_led == "No":
        return make_result(
            "USB_POWER_STATUS_CONFLICT",
            (
                "the computer is reported to detect Arduino Uno R3, "
                "but its ON power LED is reported as off. "
                "these observations need to be verified before "
                "diagnosing an Arduino IDE port problem."
            ),
            [
                make_recommendation(
                    "disconnect and reconnect the board. "
                    "check whether the ON power LED turns on.",
                    USB_DETECTION_SOURCE,
                ),
                make_recommendation(
                    "try a known working USB data cable and connect "
                    "the board directly to the computer.",
                    USB_DETECTION_SOURCE,
                ),
                make_recommendation(
                    "disconnect jumper wires and external connections "
                    "before testing again.",
                    USB_DETECTION_SOURCE,
                ),
                make_recommendation(
                    get_operating_system_instructions(operating_system),
                    USB_DETECTION_SOURCE,
                ),
            ],
            "after reconnecting the board with a known working data USB cable, does the ON power LED turn on?",
        )

    if ide_port is None:
        return make_result(
            "IDE_PORT_NOT_CHECKED",
            (
                "the computer detects the board, but the availability "
                "of a port in Arduino IDE has not been confirmed."
            ),
            [
                make_recommendation(
                    "open the board selector in Arduino IDE 2 "
                    "or check Tools > Port.",
                    IDE_BOARD_PORT_SOURCE,
                )
            ],
            "does Arduino IDE display an available port?",
        )

    if ide_port == "No":
        return make_result(
            "IDE_PORT_MISSING",
            (
                "the operating system detects the board, but "
                "Arduino IDE does not display an available port for it."
            ),
            [
                make_recommendation(
                    "disconnect and reconnect Arduino Uno R3.",
                    USB_DETECTION_SOURCE,
                ),
                make_recommendation(
                    "close and reopen the board selector or Tools > Port "
                    "menu to refresh the available devices.",
                    USB_DETECTION_SOURCE,
                ),
                make_recommendation(
                    "check the device name displayed by the operating "
                    "system and verify that it corresponds to Arduino Uno R3.",
                    USB_DETECTION_SOURCE,
                ),
            ],
            "after reconnecting the board and refreshing Arduino IDE, does the port appear?",
        )

    if ide_port == "I don't know":
        return make_result(
            "IDE_PORT_UNKNOWN",
            (
                "the operating system detects the board, but "
                "port availability in Arduino IDE has not been confirmed."
            ),
            [
                make_recommendation(
                    "open the board selector in Arduino IDE 2 "
                    "or check Tools > Port.",
                    IDE_BOARD_PORT_SOURCE,
                )
            ],
            "does Arduino IDE display an available port?",
        )

    if port_selected is None:
        return make_result(
            "PORT_SELECTION_NOT_CHECKED",
            (
                "the computer and Arduino IDE detect the board, "
                "but the selected board and port have not been confirmed."
            ),
            [
                make_recommendation(
                    "check the selected board and port in Arduino IDE.",
                    IDE_BOARD_PORT_SOURCE,
                )
            ],
            "have you selected Arduino Uno and its corresponding port?",
        )

    if port_selected == "No":
        return make_result(
            "PORT_NOT_SELECTED",
            (
                "the computer and Arduino IDE detect the board, "
                "but the corresponding board and port have not "
                "been selected."
            ),
            [
                make_recommendation(
                    "select Arduino Uno in the board selector.",
                    IDE_BOARD_PORT_SOURCE,
                ),
                make_recommendation(
                    "select the serial port that corresponds "
                    "to the connected Arduino Uno R3.",
                    IDE_BOARD_PORT_SOURCE,
                ),
            ],
            "have you selected Arduino Uno and its corresponding port?",
        )

    if port_selected == "I don't know":
        return make_result(
            "PORT_SELECTION_UNKNOWN",
            (
                "the board and a port are visible, but the selected "
                "configuration has not been confirmed."
            ),
            [
                make_recommendation(
                    "check the selected board and port in Arduino IDE. "
                    "make sure the selected port belongs to the connected board.",
                    IDE_BOARD_PORT_SOURCE,
                )
            ],
            "is Arduino Uno and its corresponding port selected?",
        )

    return make_result(
        "USB_CONNECTION_READY",
        (
            "the computer detects Arduino Uno R3, Arduino IDE "
            "displays an available port, and the port is selected. "
            "the USB connection appears to be configured correctly."
        ),
        [
            make_recommendation(
                "the USB connection appears to be working. "
                "if sketch upload still fails, continue with "
                "the Sketch Upload Errors diagnostic scenario.",
                IDE_BOARD_PORT_SOURCE,
            )
        ],
        "is your remaining problem related to uploading a sketch rather than USB detection?",
        status="usb_connection_ready",
    )

def analyze_usb_follow_up(device_name, operating_system):
    device_name = str(device_name).strip()
    normalized = device_name.lower()

    if not normalized:
        return make_result(
            "DEVICE_NAME_NOT_PROVIDED",
            "the exact USB device name has not been provided.",
            [
                make_recommendation(
                    get_operating_system_instructions(operating_system),
                    UNKNOWN_DEVICE_SOURCE,
                )
            ],
            "please enter the exact device name displayed by your operating system.",
        )

    if "atmega16u2 dfu" in normalized or "atmega8u2 dfu" in normalized:
        return make_result(
            "USB_DFU_MODE_IDENTIFIED",
            (
                "the operating system identifies the USB-to-serial "
                "converter as an ATmega16U2 or ATmega8U2 DFU device. "
                "this is consistent with the firmware recovery "
                "scenario described by Arduino."
            ),
            [
                make_recommendation(
                    "follow the official Arduino USB-to-serial firmware "
                    "recovery instructions for Arduino Uno Rev3. "
                    "confirm the converter model and select the "
                    "firmware intended for Uno Rev3.",
                    USB_FIRMWARE_SOURCE,
                )
            ],
            "after completing the official recovery procedure, does your computer recognize Arduino Uno R3?",
        )

    if "unknown device" in normalized or "composite device" in normalized:
        return make_result(
            "USB_FIRMWARE_RECOVERY_CANDIDATE",
            (
                "the reported device name matches one of the USB "
                "identification problems documented by Arduino for "
                "Uno Rev3 and earlier boards. missing or corrupted "
                "USB-to-serial firmware is a possible cause, "
                "but it has not yet been confirmed."
            ),
            [
                make_recommendation(
                    "confirm that the connected board is an Arduino "
                    "Uno Rev3 and that the device identification "
                    "problem persists with a known working data USB cable.",
                    UNKNOWN_DEVICE_SOURCE,
                ),
                make_recommendation(
                    "review the official Arduino USB-to-serial firmware "
                    "recovery instructions before attempting recovery.",
                    USB_FIRMWARE_SOURCE,
                ),
            ],
            "does the computer still display unknown device or composite device after reconnecting the board?",
        )

    is_serial_device = (
        "arduino uno" in normalized
        or "usb serial" in normalized
        or "/dev/ttyacm" in normalized
        or "/dev/ttyusb" in normalized
        or "/dev/cu." in normalized
        or bool(re.search(r"\bCOM\d+\b", device_name, re.IGNORECASE))
    )

    if is_serial_device:
        return make_result(
            "USB_SERIAL_DEVICE_IDENTIFIED",
            (
                "the reported device name appears to identify "
                "a serial device. it still needs to be confirmed "
                "that this device belongs to Arduino Uno R3."
            ),
            [
                make_recommendation(
                    "disconnect Arduino Uno R3 and check whether "
                    "the reported device or port disappears.",
                    IDE_BOARD_PORT_SOURCE,
                ),
                make_recommendation(
                    "reconnect the board and select the corresponding "
                    "port in Arduino IDE.",
                    IDE_BOARD_PORT_SOURCE,
                ),
            ],
            "does the reported device or port disappear when you disconnect Arduino Uno R3?",
        )

    return make_result(
        "USB_DEVICE_NAME_UNCLASSIFIED",
        (
            "the reported device name does not match the currently "
            "implemented USB diagnostic patterns. more information "
            "is required before recommending firmware recovery."
        ),
        [
            make_recommendation(
                "copy the complete device name displayed by your "
                "operating system and check its device properties.",
                UNKNOWN_DEVICE_SOURCE,
            )
        ],
        "can you provide the complete device name, including any manufacturer or hardware identification shown?",
    )

def analyze_answers(scenario_id, answers):
    if scenario_id == "USB_NO_PORT":
        return analyze_usb_answers(answers)
    return None

def validate_result(result):
    required_fields = {
        "branch_id",
        "diagnosis",
        "recommendations",
        "follow_up_question",
        "status",
    }
    if not isinstance(result, dict):
        return False
    if not required_fields.issubset(result):
        return False
    if not isinstance(result["recommendations"], list):
        return False
    for item in result["recommendations"]:
        if not isinstance(item, dict):
            return False
        if "text" not in item or "source" not in item:
            return False
    return True

def run_branch_tests():
    test_cases = [
        (
            "no power and no USB detection",
            {"operating_system": "Windows", "power_led": "No", "port_visibility": "No"},
            "USB_POWER_ISSUE",
        ),
        (
            "unknown USB device with IDE port",
            {"operating_system": "Linux", "power_led": "I don't know", "port_visibility": "Unknown USB device", "ide_port": "Yes"},
            "USB_UNKNOWN_DEVICE",
        ),
        (
            "unknown USB device with power LED off",
            {"operating_system": "Linux", "power_led": "No", "port_visibility": "Unknown USB device", "ide_port": "Yes"},
            "USB_UNKNOWN_DEVICE",
        ),
        (
            "computer detects board, IDE port missing",
            {"operating_system": "macOS", "power_led": "Yes", "port_visibility": "Yes", "ide_port": "No"},
            "IDE_PORT_MISSING",
        ),
        (
            "computer detects board but power LED is off",
            {"operating_system": "macOS", "power_led": "No", "port_visibility": "Yes", "ide_port": "No"},
            "USB_POWER_STATUS_CONFLICT",
        ),
        (
            "port detected but not selected",
            {"operating_system": "Windows", "power_led": "Yes", "port_visibility": "Yes", "ide_port": "Yes", "port_selected": "No"},
            "PORT_NOT_SELECTED",
        ),
        (
            "USB connection ready",
            {"operating_system": "Linux", "power_led": "Yes", "port_visibility": "Yes", "ide_port": "Yes", "port_selected": "Yes"},
            "USB_CONNECTION_READY",
        ),
        (
            "computer detection unknown",
            {"operating_system": "Linux", "power_led": "I don't know", "port_visibility": "I don't know"},
            "OS_DETECTION_UNKNOWN",
        ),
        (
            "missing operating system",
            {"power_led": "Yes", "port_visibility": "No"},
            "INCOMPLETE_ANSWERS",
        ),
        (
            "contradictory computer and IDE detection",
            {"operating_system": "Windows", "power_led": "Yes", "port_visibility": "No", "ide_port": "Yes"},
            "ANSWER_CONFLICT",
        ),
    ]

    print("usb answer analysis tests")
    print("=" * 65)
    all_passed = True

    for name, answers, expected in test_cases:
        result = analyze_usb_answers(answers)
        branch_passed = result["branch_id"] == expected
        schema_passed = validate_result(result)
        passed = branch_passed and schema_passed
        print(f"\n{name}")
        print(f"expected: {expected}")
        print(f"actual:   {result['branch_id']}")
        print("schema:", "passed" if schema_passed else "failed")
        print("result:", "passed" if passed else "failed")
        if not passed:
            all_passed = False

    print("\noverall result:")
    print("all tests passed" if all_passed else "some tests failed")
    return all_passed

if __name__ == "__main__":
    run_branch_tests()