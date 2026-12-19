"""
Arduino Troubleshooter
Diagnostic Rules for Arduino Uno R3

This module contains predefined diagnostic rules for all
registered diagnostic scenarios.

Diagnostic approach:
- USB_NO_PORT: guided diagnosis is handled by analyze_answers.py.
- Other scenarios: rule-based diagnostic guidance.
"""
RULES = {
    "USB_NO_PORT": {
        "rule_id": "USB_NO_PORT",
        "title": "Arduino Uno R3 is not detected",
        "diagnosis": (
            "The computer or Arduino IDE cannot detect the "
            "Arduino Uno R3 board."
        ),

        "possible_causes": [
            "USB cable is damaged or supports charging only.",
            "USB port or computer connection is not working correctly.",
            "The USB-to-serial interface is not detected.",
            "The board does not receive sufficient power.",
            "The operating system does not recognize the connected device.",
            "The required serial port is unavailable."
        ],

        "checks": [
            "Check whether the ON power LED is illuminated.",
            "Try a known-working USB data cable.",
            "Try another USB port on the computer.",
            "Check whether the operating system detects the board.",
            "Open Arduino IDE and inspect the available ports.",
            "Disconnect other USB devices temporarily if necessary."
        ],

        "recommendations": [
            "Use a known-working USB data cable that supports data transfer.",
            "Connect the board directly to another USB port.",
            "Check the operating system device list for the Arduino board.",
            "If an Unknown USB Device appears, investigate the USB connection and device recognition.",
            "If the board is detected by the computer but not by the IDE, check the IDE port selection.",
            "If the board is not detected, consult the official Arduino troubleshooting guide."
        ],

        "follow_up_question": (
            "Does the computer recognize the Arduino board "
            "when it is connected through USB?"
        ),

        "trigger_phrases": [
            "arduino not detected",
            "arduino not recognized",
            "no port available",
            "port not showing",
            "usb device not recognized",
            "unknown usb device",
            "arduino uno not detected"
        ],

        "query_terms": [
            "Arduino Uno R3 USB connection not detected serial port"
        ],

        "source_urls": [
            "https://support.arduino.cc/hc/en-us/articles/4412955149586-If-your-board-is-not-detected-by-Arduino-IDE",
            "https://support.arduino.cc/hc/en-us/articles/4411209176722-If-Arduino-UNO-Rev3-or-earlier-or-Mega-is-not-recognized-by-the-computer"
        ]
    },

    "WRONG_BOARD_SELECTION": {
        "rule_id": "WRONG_BOARD_SELECTION",
        "title": "Wrong board selected",

        "diagnosis": (
            "The selected board configuration in Arduino IDE "
            "may not match the connected Arduino Uno R3."
        ),

        "possible_causes": [
            "A different Arduino board is selected.",
            "The Arduino Uno board platform is not installed.",
            "The selected board configuration is incorrect.",
            "The IDE is using an incorrect board profile."
        ],

        "checks": [
            "Open the Tools menu in Arduino IDE.",
            "Inspect the selected board.",
            "Check whether Arduino Uno is selected.",
            "Open Boards Manager and check whether the Arduino AVR Boards platform is installed.",
            "Verify that the connected hardware is an Arduino Uno R3."
        ],

        "recommendations": [
            "Select Arduino Uno from the board selection menu.",
            "If Arduino Uno is unavailable, install Arduino AVR Boards using Boards Manager.",
            "Reconnect the board after changing the board selection.",
            "Verify that the selected board matches the physical hardware.",
            "Try compiling and uploading a basic example sketch."
        ],

        "follow_up_question": (
            "Is Arduino Uno selected in the Arduino IDE board menu?"
        ),

        "trigger_phrases": [
            "wrong board selected",
            "incorrect board",
            "board not selected",
            "arduino uno not selected",
            "wrong board configuration"
        ],

        "query_terms": [
            "Arduino IDE select Arduino Uno board Arduino AVR Boards"
        ],

        "source_urls": [
            "https://docs.arduino.cc/software/ide-v2/tutorials/getting-started/ide-v2-uploading-a-sketch",
            "https://docs.arduino.cc/software/ide-v2/tutorials/ide-v2-board-manager/"
        ]
    },

    "UPLOAD_FAILURE": {
        "rule_id": "UPLOAD_FAILURE",
        "title": "Arduino sketch upload failure",

        "diagnosis": (
            "The Arduino IDE cannot successfully upload the compiled "
            "sketch to the connected Arduino Uno R3."
        ),

        "possible_causes": [
            "The wrong board is selected.",
            "The wrong serial port is selected.",
            "The USB connection is unstable.",
            "Another application is using the serial port.",
            "A connected device interferes with serial communication.",
            "The bootloader or USB-to-serial communication may have a problem."
        ],

        "checks": [
            "Verify that the sketch compiles successfully.",
            "Check the selected board in Arduino IDE.",
            "Check the selected serial port.",
            "Close other applications that may use the serial port.",
            "Disconnect external devices from pins 0 (RX) and 1 (TX).",
            "Try another USB cable and USB port.",
            "Read the complete upload error message."
        ],

        "recommendations": [
            "Compile the sketch using Verify before attempting to upload it.",
            "Select Arduino Uno as the target board.",
            "Select the serial port associated with the connected board.",
            "Close Serial Monitor and other applications that may occupy the port.",
            "Temporarily disconnect external devices from pins 0 and 1.",
            "Try a known-working USB data cable.",
            "If the error persists, follow the official Arduino upload troubleshooting instructions."
        ],

        "follow_up_question": (
            "What is the exact error message displayed "
            "when the upload fails?"
        ),

        "trigger_phrases": [
            "upload failed",
            "failed uploading",
            "sketch upload error",
            "upload error",
            "programmer is not responding",
            "avrdude error",
            "cannot upload sketch"
        ],

        "query_terms": [
            "Arduino Uno R3 sketch upload failed avrdude troubleshooting"
        ],

        "source_urls": [
            "https://support.arduino.cc/hc/en-us/articles/4403365313810-If-your-sketch-doesn-t-upload",
            "https://docs.arduino.cc/software/ide-v2/tutorials/getting-started/ide-v2-uploading-a-sketch"
        ]
    },

    "LINUX_PERMISSION": {
        "rule_id": "LINUX_PERMISSION",
        "title": "Linux serial port permission issue",

        "diagnosis": (
            "The current Linux user may not have permission "
            "to access the Arduino serial port."
        ),

        "possible_causes": [
            "The user is not a member of the required serial-port group.",
            "The serial device permissions do not allow access.",
            "The Arduino port is being used by another process.",
            "The selected serial device is incorrect."
        ],

        "checks": [
            "Identify the Arduino serial device, for example /dev/ttyACM0 or /dev/ttyUSB0.",
            "Inspect the device permissions.",
            "Check the user's group membership.",
            "Check whether another process is using the serial port.",
            "Reconnect the Arduino and check whether the device name changes."
        ],

        "recommendations": [
            "Check the official Arduino instructions for Linux serial-port access.",
            "On distributions using the dialout group, check whether the current user belongs to that group.",
            "If necessary, add the user to the appropriate serial-port group using the operating system's documented procedure.",
            "Log out and log back in after changing group membership.",
            "Close other applications that may be using the serial port.",
            "Avoid permanently changing device permissions without understanding the security implications."
        ],

        "follow_up_question": (
            "Does Arduino IDE display a permission denied "
            "or access denied message?"
        ),

        "trigger_phrases": [
            "linux permission denied",
            "permission denied",
            "access denied serial port",
            "cannot access tty",
            "dialout group",
            "linux serial port permission"
        ],

        "query_terms": [
            "Arduino Linux serial port permission denied dialout group"
        ],

        "source_urls": [
            "https://support.arduino.cc/hc/en-us/articles/360016495679-Fix-port-access-on-Linux"
        ]
    },

    "POWER_SUPPLY": {
        "rule_id": "POWER_SUPPLY",
        "title": "Arduino Uno R3 power supply issue",

        "diagnosis": (
            "The Arduino Uno R3 may have an unstable, missing, "
            "or insufficient power supply."
        ),

        "possible_causes": [
            "The USB cable or USB port is not working.",
            "The external power supply is unsuitable.",
            "A connected component consumes excessive current.",
            "Incorrect wiring causes a short circuit.",
            "The power connection is unstable."
        ],

        "checks": [
            "Check whether the ON power LED is illuminated.",
            "Try a known-working USB cable and USB port.",
            "Disconnect external components and test the board alone.",
            "Check the external power supply voltage and polarity.",
            "Inspect the circuit for short circuits and incorrect connections.",
            "Check whether the board resets when external components are connected."
        ],

        "recommendations": [
            "Test the board using a known-working USB data cable.",
            "If the power LED is off, disconnect external components and test the board using USB power only.",
            "For external input, check the recommended voltage range for the Uno R3.",
            "The recommended external input range through the barrel jack is 7–12 V.",
            "Investigate excessive current consumption if the board resets unexpectedly.",
            "Do not connect high-current loads directly to the Arduino 5V pin.",
            "Disconnect power before modifying circuit wiring."
        ],

        "follow_up_question": (
            "Does the Arduino ON power LED turn on "
            "when the board is connected using USB power only?"
        ),

        "trigger_phrases": [
            "arduino does not turn on",
            "power led is off",
            "board resets unexpectedly",
            "power supply problem",
            "arduino no power",
            "board has no power"
        ],

        "query_terms": [
            "Arduino Uno R3 power supply external power voltage power LED reset"
        ],

        "source_urls": [
            "https://docs.arduino.cc/hardware/uno-rev3",
            "https://docs.arduino.cc/tutorials/uno-rev3/board-anatomy"
        ]
    },

    "COMPILATION_ERROR": {
        "rule_id": "COMPILATION_ERROR",
        "title": "Arduino sketch compilation error",

        "diagnosis": (
            "The sketch contains a compilation error or requires "
            "a missing library or board platform."
        ),

        "possible_causes": [
            "A required library is not installed.",
            "A variable or function is not declared.",
            "The sketch contains a syntax error.",
            "A function name or variable name is misspelled.",
            "The sketch is missing required structure.",
            "The selected board platform is unavailable."
        ],

        "checks": [
            "Click Verify to compile the sketch without uploading it.",
            "Read the first meaningful error in the compiler output.",
            "Check whether all required libraries are installed.",
            "Check variable and function names.",
            "Inspect semicolons, parentheses, and curly braces.",
            "Check that setup() and loop() are defined."
        ],

        "recommendations": [
            "If a library cannot be found, install the required library using Library Manager.",
            "If a variable was not declared, check its spelling, declaration, and scope.",
            "If a syntax error is reported, inspect the reported line and the lines immediately before it.",
            "Check that function and variable names use consistent capitalization.",
            "Make sure the sketch contains setup() and loop() functions.",
            "Read the first specific compiler error instead of relying only on the final exit status message.",
            "Verify that the required board platform is installed."
        ],

        "follow_up_question": (
            "What is the first specific compilation error "
            "shown in the Arduino IDE output?"
        ),

        "trigger_phrases": [
            "sketch compilation failed",
            "compilation error",
            "missing library",
            "variable was not declared",
            "not declared in this scope",
            "expected primary expression",
            "expected semicolon",
            "fatal error"
        ],

        "query_terms": [
            "Arduino IDE sketch compilation error missing library variable not declared syntax error"
        ],

        "source_urls": [
            "https://support.arduino.cc/hc/en-us/articles/4402764401554-If-your-sketch-doesn-t-compile",
            "https://docs.arduino.cc/software/ide-v2/tutorials/ide-v2-installing-a-library/"
        ]
    },

    "PIN_ISSUE": {
        "rule_id": "PIN_ISSUE",
        "title": "Arduino digital or analog pin issue",

        "diagnosis": (
            "The pin may be configured incorrectly, connected incorrectly, "
            "or used with an unsuitable input or output signal."
        ),

        "possible_causes": [
            "The pin mode is not configured correctly.",
            "The wrong pin number is used in the sketch.",
            "The LED or other component is connected incorrectly.",
            "The analog input is not receiving a valid voltage.",
            "The input pin is floating.",
            "The circuit does not have a common ground."
        ],

        "checks": [
            "Compare the pin number in the sketch with the physical wiring.",
            "Check whether pinMode() configures the pin correctly.",
            "For digital output, inspect the digitalWrite() call.",
            "For analog input, check whether the sensor is connected to A0–A5.",
            "Check the ground connection between the Arduino and external circuit.",
            "Test the pin using a simple example sketch."
        ],

        "recommendations": [
            "For a digital output, configure the pin using pinMode(pin, OUTPUT) before calling digitalWrite().",
            "For a digital input, use INPUT or INPUT_PULLUP as appropriate for the circuit.",
            "If an LED does not turn on, check its polarity and use a suitable current-limiting resistor.",
            "If an analog input always reads zero, check the sensor output voltage, wiring, and GND connection.",
            "On Arduino Uno R3, use A0–A5 for analogRead() inputs.",
            "An unconnected analog input can produce unstable readings.",
            "Test the circuit with a minimal sketch before reconnecting other components."
        ],

        "follow_up_question": (
            "Is the problem related to a digital output, "
            "a digital input, or an analog input?"
        ),

        "trigger_phrases": [
            "digital pin does not respond",
            "analog input always reads zero",
            "led does not turn on",
            "pin is not working",
            "analog pin problem",
            "digital output not working"
        ],

        "query_terms": [
            "Arduino Uno R3 digital pin analog input pinMode digitalWrite analogRead"
        ],

        "source_urls": [
            "https://docs.arduino.cc/language-reference/en/functions/digital-io/pinMode",
            "https://docs.arduino.cc/language-reference/en/functions/digital-io/digitalWrite",
            "https://docs.arduino.cc/language-reference/en/functions/analog-io/analogRead"
        ]
    },

    "SENSOR_MODULE_ISSUE": {
        "rule_id": "SENSOR_MODULE_ISSUE",
        "title": "Arduino sensor or module issue",

        "diagnosis": (
            "The sensor or external module may have a wiring, "
            "power, communication, or configuration problem."
        ),

        "possible_causes": [
            "The module is connected to incorrect pins.",
            "The module has an unsuitable supply voltage.",
            "The Arduino and module do not share a common ground.",
            "The I2C address or communication settings are incorrect.",
            "Breadboard connections are loose or incorrectly aligned.",
            "The wrong library or sensor configuration is used."
        ],

        "checks": [
            "Check the module pin labels and wiring diagram.",
            "Check the module voltage requirements.",
            "Make sure Arduino GND and module GND are connected.",
            "For I2C modules on Uno R3, check SDA on A4 and SCL on A5.",
            "Check the I2C address and communication protocol.",
            "Inspect breadboard rows, power rails, and jumper wires.",
            "Test the module with a minimal example sketch."
        ],

        "recommendations": [
            "Check the sensor datasheet to confirm its supply voltage and signal levels.",
            "Connect module GND to Arduino GND.",
            "For I2C on Uno R3, check SDA (A4) and SCL (A5).",
            "Use an I2C scanner to check whether an I2C device responds at an address.",
            "For SPI modules, check MOSI, MISO, SCK, and chip-select connections.",
            "If readings are incorrect, verify the sensor type, library, calibration, and measurement units.",
            "If the module does not respond, test it separately with a minimal example.",
            "Check that breadboard power rails are connected and jumper wires make proper contact."
        ],

        "follow_up_question": (
            "Is the module connected using I2C, SPI, "
            "or ordinary digital or analog pins?"
        ),

        "trigger_phrases": [
            "sensor is not detected",
            "sensor returns incorrect readings",
            "module does not respond",
            "breadboard connection problem",
            "sensor problem",
            "sensor not working",
            "module not detected"
        ],

        "query_terms": [
            "Arduino Uno R3 sensor module troubleshooting I2C SPI breadboard wiring"
        ],

        "source_urls": [
            "https://docs.arduino.cc/learn/communication/wire",
            "https://docs.arduino.cc/tutorials/uno-rev3/board-anatomy",
            "https://docs.arduino.cc/learn/starting-guide/getting-started-arduino"
        ]
    },

    "SERIAL_COMMUNICATION_ISSUE": {
        "rule_id": "SERIAL_COMMUNICATION_ISSUE",
        "title": "Arduino serial communication issue",

        "diagnosis": (
            "Serial communication may be incorrectly configured, "
            "or the transmitting and receiving devices may not "
            "be connected correctly."
        ),

        "possible_causes": [
            "Serial.begin() is missing or uses an unexpected baud rate.",
            "The Serial Monitor baud rate does not match the sketch.",
            "The wrong serial port is selected.",
            "TX and RX connections are reversed or missing.",
            "The Arduino and external device do not share a common ground.",
            "Pins 0 and 1 conflict with USB serial communication."
        ],

        "checks": [
            "Check that Serial.begin() is called in setup().",
            "Compare the sketch baud rate with the Serial Monitor setting.",
            "Check the selected serial port in Arduino IDE.",
            "Check TX and RX wiring when using an external serial device.",
            "Check the common GND connection.",
            "Check whether pins 0 and 1 are being used by another device.",
            "Test communication with a minimal serial example."
        ],

        "recommendations": [
            "Add Serial.begin(9600) or another suitable baud rate inside setup().",
            "Set the Serial Monitor to exactly the same baud rate as Serial.begin().",
            "Use Serial.println() to test whether the sketch sends output.",
            "Make sure the correct Arduino port is selected in the IDE.",
            "When connecting an external serial device, connect TX to RX and RX to TX, and connect GND to GND.",
            "On Uno R3, pins 0 (RX) and 1 (TX) are also connected to the USB-to-serial interface. Avoid using them for another device while uploading or using USB serial.",
            "Test communication with a minimal serial example before adding other code."
        ],

        "follow_up_question": (
            "Does the Serial Monitor show no output, incorrect characters, "
            "or does the Arduino fail to receive serial data?"
        ),

        "trigger_phrases": [
            "serial monitor shows no output",
            "incorrect baud rate",
            "arduino does not receive serial data",
            "serial communication problem",
            "serial monitor problem",
            "serial data not received",
            "wrong baud rate"
        ],

        "query_terms": [
            "Arduino Uno R3 Serial Monitor Serial.begin baud rate TX RX communication"
        ],

        "source_urls": [
            "https://docs.arduino.cc/language-reference/en/functions/communication/serial/begin/",
            "https://docs.arduino.cc/tutorials/uno-rev3/board-anatomy"
        ]
    }

}

def get_rule(rule_id):
    if not isinstance(rule_id, str):
        return None
    return RULES.get(rule_id.strip().upper())
def get_all_rules():
    return RULES


def get_rule_ids():
    return list(RULES.keys())


def validate_rules():
    required_fields = [
        "rule_id",
        "title",
        "diagnosis",
        "possible_causes",
        "checks",
        "recommendations",
        "follow_up_question",
        "trigger_phrases",
        "query_terms",
        "source_urls",
    ]

    errors = []
    for rule_id, rule in RULES.items():
        if not isinstance(rule, dict):
            errors.append(
                f"{rule_id}: rule must be a dictionary."
            )
            continue

        for field in required_fields:
            if field not in rule:
                errors.append(
                    f"{rule_id}: missing field '{field}'."
                )

        if rule.get("rule_id") != rule_id:
            errors.append(
                f"{rule_id}: rule_id does not match dictionary key."
            )

        for field in (
            "possible_causes",
            "checks",
            "recommendations",
            "trigger_phrases",
            "query_terms",
            "source_urls",
        ):
            if field in rule and not isinstance(rule[field], list):
                errors.append(
                    f"{rule_id}: '{field}' must be a list."
                )

        if not rule.get("diagnosis"):
            errors.append(
                f"{rule_id}: diagnosis cannot be empty."
            )

        if not rule.get("recommendations"):
            errors.append(
                f"{rule_id}: recommendations cannot be empty."
            )

    return errors


def match_rule_by_text(text):
    if not isinstance(text, str) or not text.strip():
        return []
    normalized_text = text.lower()
    matches = []
    for rule_id, rule in RULES.items():
        matched_phrases = [
            phrase
            for phrase in rule["trigger_phrases"]
            if phrase.lower() in normalized_text
        ]

        if matched_phrases:
            matches.append({
                "rule_id": rule_id,
                "title": rule["title"],
                "matched_phrases": matched_phrases,
            })

    return matches

def run_rule_tests():
    errors = validate_rules()
    expected_rule_ids = {
        "USB_NO_PORT",
        "WRONG_BOARD_SELECTION",
        "UPLOAD_FAILURE",
        "LINUX_PERMISSION",
        "POWER_SUPPLY",
        "COMPILATION_ERROR",
        "PIN_ISSUE",
        "SENSOR_MODULE_ISSUE",
        "SERIAL_COMMUNICATION_ISSUE",
    }

    actual_rule_ids = set(RULES.keys())
    missing_rules = expected_rule_ids - actual_rule_ids
    unexpected_rules = actual_rule_ids - expected_rule_ids

    if missing_rules:
        errors.append(
            f"Missing rules: {sorted(missing_rules)}"
        )

    if unexpected_rules:
        errors.append(
            f"Unexpected rules: {sorted(unexpected_rules)}"
        )

    if errors:
        print("\nDIAGNOSTIC RULE TESTS: FAILED")

        for error in errors:
            print(f"- {error}")

        return False

    print(f"Registered rules: {len(RULES)}")
    for rule_id, rule in RULES.items():
        print(f"- {rule_id}: {rule['title']}")

    return True


if __name__ == "__main__":
    run_rule_tests()
