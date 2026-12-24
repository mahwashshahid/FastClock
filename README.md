# Fastclock

Intermittent fasting timer for your phone. Set when your fast starts and how many hours it lasts, then get
alarms for the eating window and your medication, and track water, calories, protein, carbs, fat and fiber.

## Option 1: Install as a web app (no APK)

1. Put the files in `www/` on any HTTPS static host (GitHub Pages, Netlify, Cloudflare Pages).
2. Open the link in Chrome on your phone, then menu > Install app (or Add to Home screen).

Alarms in the web version ring while the app is open or running in the background. Android may pause a
closed web app, so use the APK if you need alarms to ring with the app closed.

## Option 2: Get an APK built for you (recommended for alarms)

1. Create a free GitHub account and a new empty repository.
2. Upload everything in this folder to it (keep the `.github` folder).
3. Open the repository's **Actions** tab, choose **Build Android APK**, click **Run workflow**.
4. After a few minutes open the finished run and download the **fastclock-apk** file. Unzip it.
5. Copy `app-debug.apk` to your phone and open it. Allow "install unknown apps" for your file manager or browser when asked.
6. On first launch, allow notifications. If asked, allow **Alarms & reminders** so alarms fire on time.

Alarms are scheduled on the phone for the next 7 days each time you open the app, so open it about once a week.

## Option 3: Android Studio

```
npm install
npx cap add android
npx cap sync android
npx cap open android
```
Add these permissions to `android/app/src/main/AndroidManifest.xml` before `<application`:
POST_NOTIFICATIONS, SCHEDULE_EXACT_ALARM, USE_EXACT_ALARM, RECEIVE_BOOT_COMPLETED, VIBRATE.
Then Build > Build APK(s).

## Editing the app

All app code is in `src/page.html`. After editing run `python3 tools/build.py` to regenerate `www/`.

## Medical note

Fastclock is a planning aid, not medical advice. Talk to your doctor before fasting if you take insulin or
diabetes medicine, blood pressure medicine, are pregnant or breastfeeding, are under 18, or have an eating disorder.
