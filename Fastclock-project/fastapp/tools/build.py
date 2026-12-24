import os, re, json, sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src', 'page.html')
WWW = os.path.join(ROOT, 'www')
os.makedirs(WWW, exist_ok=True)
os.makedirs(os.path.join(ROOT, '.github', 'workflows'), exist_ok=True)

page = open(SRC, encoding='utf-8').read()
cut = page.index('<div class="app">')
head, body = page[:cut], page[cut:]

standalone = f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0B7A75">
<meta name="color-scheme" content="light dark">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-192.png">
<style>:root{{color-scheme:light;padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}}body{{margin:0}}[hidden]{{display:none!important}}</style>
{head}
</head><body>
{body}
<script>if('serviceWorker' in navigator&&location.protocol.indexOf('http')===0&&!window.Capacitor){{navigator.serviceWorker.register('sw.js').catch(function(){{}})}}</script>
</body></html>
"""
open(os.path.join(WWW, 'index.html'), 'w', encoding='utf-8').write(standalone)

json.dump({
    "name": "Fastclock", "short_name": "Fastclock",
    "description": "Intermittent fasting timer with eating, medication and water alarms.",
    "start_url": "./", "scope": "./", "display": "standalone", "orientation": "portrait",
    "background_color": "#0D171C", "theme_color": "#0B7A75",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}
    ]
}, open(os.path.join(WWW, 'manifest.webmanifest'), 'w'), indent=2)

open(os.path.join(WWW, 'sw.js'), 'w').write("""const CACHE = 'fastclock-v1';
const SHELL = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    fetch(e.request).then(r => {
      if (r.ok) { const cp = r.clone(); caches.open(CACHE).then(c => c.put(e.request, cp)); }
      return r;
    }).catch(() => caches.match(e.request).then(m => m || caches.match('index.html')))
  );
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(self.clients.matchAll({ type: 'window' }).then(cs => {
    for (const c of cs) { if ('focus' in c) return c.focus(); }
    return self.clients.openWindow('./');
  }));
});
""")

# icon: teal square, white progress ring, amber end dot
def icon(size):
    k = 4
    s = size * k
    im = Image.new('RGBA', (s, s), (11, 122, 117, 255))
    d = ImageDraw.Draw(im)
    c = s / 2
    r = s * 0.29
    w = int(s * 0.07)
    box = [c - r, c - r, c + r, c + r]
    d.arc(box, 0, 360, fill=(255, 255, 255, 80), width=w)
    d.arc(box, -90, 150, fill=(255, 255, 255, 255), width=w)
    import math
    ang = math.radians(150)
    ex, ey = c + r * math.cos(ang), c + r * math.sin(ang)
    dr = w * 0.95
    d.ellipse([ex - dr, ey - dr, ex + dr, ey + dr], fill=(242, 171, 60, 255))
    hw = int(s * 0.03)
    d.line([c, c, c, c - r * 0.55], fill=(255, 255, 255, 255), width=hw)
    d.line([c, c, c + r * 0.38, c + r * 0.22], fill=(255, 255, 255, 255), width=hw)
    d.ellipse([c - hw, c - hw, c + hw, c + hw], fill=(255, 255, 255, 255))
    return im.resize((size, size), Image.LANCZOS)

for n in (192, 512):
    icon(n).save(os.path.join(WWW, f'icon-{n}.png'))

json.dump({
    "name": "fastclock", "version": "1.0.0", "private": True,
    "scripts": {"sync": "cap sync android"},
    "dependencies": {
        "@capacitor/android": "^7.0.0",
        "@capacitor/core": "^7.0.0",
        "@capacitor/local-notifications": "^7.0.0"
    },
    "devDependencies": {"@capacitor/cli": "^7.0.0"}
}, open(os.path.join(ROOT, 'package.json'), 'w'), indent=2)

json.dump({"appId": "com.fastclock.app", "appName": "Fastclock", "webDir": "www"},
          open(os.path.join(ROOT, 'capacitor.config.json'), 'w'), indent=2)

open(os.path.join(ROOT, '.gitignore'), 'w').write("node_modules/\nandroid/\n")

open(os.path.join(ROOT, '.github', 'workflows', 'build-apk.yml'), 'w').write("""name: Build Android APK

on:
  workflow_dispatch:
  push:
    branches: [main, master]

jobs:
  apk:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-node@v4
        with:
          node-version: 22

      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: 21

      - name: Install dependencies
        run: npm install

      - name: Create Android project
        run: npx cap add android

      - name: Add alarm permissions
        run: |
          M=android/app/src/main/AndroidManifest.xml
          sed -i 's#<application#<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />\\n    <uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" />\\n    <uses-permission android:name="android.permission.USE_EXACT_ALARM" />\\n    <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />\\n    <uses-permission android:name="android.permission.VIBRATE" />\\n    <application#' "$M"
          grep -c "SCHEDULE_EXACT_ALARM" "$M"

      - name: Copy web files into the app
        run: npx cap sync android

      - name: Build debug APK
        run: cd android && ./gradlew assembleDebug

      - uses: actions/upload-artifact@v4
        with:
          name: fastclock-apk
          path: android/app/build/outputs/apk/debug/app-debug.apk
""")

open(os.path.join(ROOT, 'README.md'), 'w').write("""# Fastclock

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
""")
print('built')
