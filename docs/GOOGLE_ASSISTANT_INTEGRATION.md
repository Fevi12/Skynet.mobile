# Google Assistant / “Hey Google” integration

## What is supported
SKYNET can expose user-invoked Android features to the system assistant:
- Launch SKYNET by saying **“Hey Google, open SKYNET”** when Google Assistant is configured and recognizes the installed app.
- Open the system assistant from a visible SKYNET button using the Android `android.intent.action.ASSIST` intent.
- Request speech recognition from a visible button using `RecognizerIntent.ACTION_RECOGNIZE_SPEECH`.
- In a later Play-distributed release, add App Actions and `shortcuts.xml` capabilities for supported in-app tasks. Google review and Play Console publication are required before App Actions are available to end users.

## What is not possible
A normal third-party app cannot silently replace Google's hotword listener, take over “Hey Google”, listen continuously in the background without the required platform permissions and foreground-service disclosure, or force Assistant to run on every device on the Wi-Fi network.

SKYNET does not change the default digital assistant automatically. The device owner controls the default assistant, microphone permissions, Voice Match and Google account settings.

## Android integration
`GoogleAssistantBridge.java` provides explicit launch helpers:
- `openSystemAssistant(context)` asks Android to open the configured assistant.
- `startSpeechRecognition(activity, requestCode)` launches the platform recognizer and returns the result to the activity.

These helpers are entry points, not a full wake-word engine. The UI must call them only after a user action and handle `ActivityNotFoundException`.

## Google Home and other devices
For lights, speakers, displays and compatible smart-home devices, use Google's supported Home APIs / device integrations or the manufacturer's documented API. Each home/device must be linked and authorized by its owner. A Bluetooth pairing or shared Wi-Fi network does not grant SKYNET access.

## User setup
1. Install SKYNET on the Android phone.
2. Confirm Google is selected as the phone's digital assistant and configure “Hey Google” / Voice Match in Google's settings if desired.
3. Test “Hey Google, open SKYNET”.
4. Use SKYNET's visible voice button for in-app speech recognition.
5. Add App Actions only after the app has a Play Console release and the required Google review.

## Official references
- Android Assistant overview: https://developer.android.com/develop/devices/assistant/overview
- App Actions: https://developers.google.com/assistant/app/
- Speech recognition: https://developer.android.com/reference/android/speech/RecognizerIntent
- Google Home developer platform: https://developers.home.google.com/
