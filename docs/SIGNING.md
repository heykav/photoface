# Signing and notarizing the installers

The CI builds (`.github/workflows/build.yml`) are **unsigned**. They work,
but the first launch shows a warning:

- **macOS:** "photoface can't be opened because Apple cannot check it for
  malicious software." Users right-click the app, choose **Open**, then
  **Open** again (once). On macOS 15 and later they may instead need
  **System Settings > Privacy & Security > Open Anyway**.
- **Windows:** SmartScreen shows "Windows protected your PC". Users click
  **More info > Run anyway**.

Signing removes those warnings. It needs accounts and certificates that only
the owner can create, so nothing below is set up yet. Each step is opt-in:
the workflow keeps producing unsigned builds until the secrets exist.

## macOS: Developer ID signing and notarization

1. Join the Apple Developer Program (paid, yearly).
2. In Xcode or developer.apple.com, create a **Developer ID Application**
   certificate. Export it from Keychain Access as a `.p12` with a password.
3. Create an **app-specific password** for your Apple ID at
   appleid.apple.com (used by `notarytool`), and note your **Team ID**.
4. Add these repository secrets (Settings > Secrets and variables > Actions):

   | Secret | Value |
   |---|---|
   | `MACOS_CERT_P12_BASE64` | `base64 -i cert.p12` output |
   | `MACOS_CERT_PASSWORD` | the `.p12` password |
   | `MACOS_SIGN_IDENTITY` | e.g. `Developer ID Application: Your Name (TEAMID)` |
   | `APPLE_ID` | your Apple ID email |
   | `APPLE_TEAM_ID` | the 10-character team id |
   | `APPLE_APP_PASSWORD` | the app-specific password |

5. Make the secrets visible to the `build` job (a step's `if:` cannot see
   that same step's `env:`), by adding to the job in `build.yml`:

   ```yaml
   env:
     MACOS_CERT_P12_BASE64: ${{ secrets.MACOS_CERT_P12_BASE64 }}
     APPLE_APP_PASSWORD: ${{ secrets.APPLE_APP_PASSWORD }}
   ```

   Then add these steps to the macOS part, after `pyinstaller` and before
   "Disk image (macOS)":

   ```yaml
   - name: Sign app (macOS)
     if: runner.os == 'macOS' && env.MACOS_CERT_P12_BASE64 != ''
     env:
       MACOS_CERT_PASSWORD: ${{ secrets.MACOS_CERT_PASSWORD }}
       MACOS_SIGN_IDENTITY: ${{ secrets.MACOS_SIGN_IDENTITY }}
     run: |
       KC=$RUNNER_TEMP/sign.keychain-db; KCPW=$(uuidgen)
       echo "$MACOS_CERT_P12_BASE64" | base64 --decode > $RUNNER_TEMP/cert.p12
       security create-keychain -p "$KCPW" "$KC"
       security set-keychain-settings -lut 21600 "$KC"
       security unlock-keychain -p "$KCPW" "$KC"
       security import $RUNNER_TEMP/cert.p12 -P "$MACOS_CERT_PASSWORD" -A -t cert -f pkcs12 -k "$KC"
       security set-key-partition-list -S apple-tool:,apple: -k "$KCPW" "$KC"
       security list-keychains -d user -s "$KC"
       codesign --force --deep --options runtime --timestamp \
         --sign "$MACOS_SIGN_IDENTITY" dist/photoface.app
       codesign --verify --strict --verbose=2 dist/photoface.app
   ```

   and after "Disk image (macOS)":

   ```yaml
   - name: Notarize (macOS)
     if: runner.os == 'macOS' && env.APPLE_APP_PASSWORD != ''
     env:
       APPLE_ID: ${{ secrets.APPLE_ID }}
       APPLE_TEAM_ID: ${{ secrets.APPLE_TEAM_ID }}
       MACOS_SIGN_IDENTITY: ${{ secrets.MACOS_SIGN_IDENTITY }}
     run: |
       codesign --sign "$MACOS_SIGN_IDENTITY" --timestamp photoface-macOS.dmg
       xcrun notarytool submit photoface-macOS.dmg --apple-id "$APPLE_ID" \
         --team-id "$APPLE_TEAM_ID" --password "$APPLE_APP_PASSWORD" --wait
       xcrun stapler staple photoface-macOS.dmg
       spctl -a -t open --context context:primary-signature -v photoface-macOS.dmg
   ```

   `--options runtime` (the hardened runtime) is required for notarization.
   If Python or OpenCV then fails to load a library at launch, add an
   entitlements file with `com.apple.security.cs.disable-library-validation`
   and pass `--entitlements packaging/entitlements.plist` to `codesign`.
   Run the self-test step again after signing to catch this.

To sign locally instead: `codesign` the app with the same flags, run
`packaging/make_dmg.sh`, then the `notarytool` / `stapler` commands above.

## Windows: Authenticode signing

1. Get a code-signing certificate. Options, cheapest effort first:
   - **Azure Trusted Signing** (Microsoft's hosted signing service; monthly
     fee; needs identity validation). Works from CI with
     `azure/trusted-signing-action`.
   - An **OV or EV certificate** from a CA (DigiCert, Sectigo, SSL.com ...).
     Since 2023 these are issued on hardware tokens or cloud HSMs, so CI
     signing goes through the CA's cloud service (e.g. SSL.com eSigner).
   EV / Trusted Signing builds SmartScreen reputation immediately; OV
   certificates earn it over time as people download the app.
2. Sign twice: the app (`dist\photoface\photoface.exe`) before running Inno
   Setup, and the installer (`photoface-Windows-setup.exe`) after. With a
   local `.pfx`, for example:

   ```powershell
   signtool sign /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 `
     /f cert.pfx /p $env:WIN_CERT_PASSWORD dist\photoface\photoface.exe
   ```

   Inno Setup can also sign the installer and uninstaller itself: add
   `SignTool=` lines to `packaging/windows/photoface.iss` (see the Inno
   Setup documentation for `SignTool`).
3. Store certificate material only in repository secrets, never in the repo.

## Releasing

Pushing a tag such as `v1.0.0` builds all installers and creates a **draft**
GitHub release with them and a `SHA256SUMS.txt`. A draft is visible only to
people with write access. Review it, edit the notes, then press **Publish
release** on GitHub when you are ready. The workflow never publishes.
