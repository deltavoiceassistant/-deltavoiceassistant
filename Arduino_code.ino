#include <Keyboard.h>

void setup() {
  Serial.begin(9600);
  while (!Serial) { /* wait for USB serial to enumerate (Leonardo) */ }
  Keyboard.begin();
  Serial.println("READY");
}

void loop() {
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();

    if (command == "close window") {
      Keyboard.press(KEY_LEFT_ALT);
      Keyboard.press(KEY_F4);
      delay(200);
      Keyboard.releaseAll();
    }
    else if (command.startsWith("open ")) {
      // "open " is 5 chars, so substring from index 5
      Keyboard.press(KEY_LEFT_SHIFT);
      Keyboard.press(KEY_UP_ARROW);
      Keyboard.releaseAll();
      delay(300);
      Keyboard.print(command.substring(5));
      delay(500);
      Keyboard.press(KEY_RETURN);
      Keyboard.releaseAll();
    }
    else if (command.startsWith("type ")) {
      // "type " is 5 chars
      String text = command.substring(5);
      Keyboard.print(text);
    }
    else if (command.startsWith("search ")) {
      // "search " is 7 chars
      Keyboard.press(KEY_LEFT_GUI);
      Keyboard.releaseAll();
      delay(300);
      Keyboard.print(command.substring(7));
      delay(500);
      Keyboard.press(KEY_RETURN);
      Keyboard.releaseAll();
    }
  }
}