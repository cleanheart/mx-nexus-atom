بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# MX ATOM Majlis — Android MVP

This is an installable Android **offline-first MVP**, not a production social network. Source is in the existing private core repository. Generated debug APK is for local testing only.

## Real MVP functions
- Android WebView app with WebViewAssetLoader over a secure HTTPS origin, local offline HTML application.
- Arabic-primary original evidence drafts, Bangla interface and RTL Arabic blocks.
- Catalog identity cards for the 11 pictured apps/AI services. **They are not connected provider accounts or actual registered users.**
- Locally persistent user notes and local-only message drafts via WebView localStorage (capped).
- Book/PDF opening using Android's own secure file chooser and links to authorized external sources.
- Voice lesson playback through installed Android TextToSpeech voices (language availability depends on device).
- Local video maker planning: script/storyboard, file selection and device-native sharing; **no automatic AI generation, rendering, background upload or YouTube publishing in MVP**.
- Ten business-category placeholders for future modules.
- Owner **demo branch** unlock requires secure Android device credential; not remote identity verification or a password-branch security system. Production owner rights require server-side authentication, MFA and RBAC.
- Clear separation from private MX source; no secrets or artificial provider account registration.

## Build
- Android Gradle Plugin 8.7.3; Gradle 8.9; JDK 17; Android SDK 35.
- `gradle :app:assembleDebug` from `android/`. APK is `app/build/outputs/apk/debug/app-debug.apk`.
- GitHub Actions: `.github/workflows/atom-android-apk.yml`.
- Minimum Android API: 26 (Android 8.0).

## Privacy
No internet permission is required for bundled offline functionality. External book/video links open the installed browser, which may use internet access. Personal files are selected using Android Storage Access Framework: do not copy original PDFs/videos into a central cloud by default. WebView JS bridge is only reachable from the trusted bundled origin. No analytics SDK, ad SDK, provider API keys or payment processing.

## Security
- HTTPS-style app assets are served through WebViewAssetLoader; external navigation opens browser.
- No arbitrary file or network access from embedded JavaScript.
- Session-level owner demo branch uses Android Keyguard confirmation only, not a claim of verifiable account ownership.
- No assertion that basmala, Quranic metrics, custom grammar, or source-code hashes make software immune to hackers.

## Next architecture
Backend: OIDC/passkeys + MFA -> role policies -> author/moderation -> verified evidence & claims -> AI adapter receipts -> payments/video adapters opt-in. Each new external AI remains provider-controlled, with credentials stored only on authorized server or device keychain. See `docs/MX_ATOM_ANDROID_SOCIAL_MASTER_PLAN_AR_BN.md`.
