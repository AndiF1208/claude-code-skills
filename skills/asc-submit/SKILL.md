---
name: asc-submit
description: Submit or resubmit an iOS or macOS app version with all its In-App Purchases and subscriptions to App Store Connect for review via the App Store Connect API, avoiding the common failures (Guideline 2.1(b) missing IAPs, MISSING_METADATA, IMAGE_INCORRECT_DIMENSIONS on review screenshots, stuck rejected submissions, missing subscription group version). Use when submitting an app, attaching IAPs, uploading IAP review screenshots or fixing an App Review rejection.
---

# asc-submit: reliable App Store Connect submission

Follow the steps in order. Each one exists because skipping it causes a real
rejection or a stuck asset. All calls go to `https://api.appstoreconnect.apple.com`
with a JWT signed by an App Store Connect API key (ES256, `aud: appstoreconnect-v1`,
lifetime at most 20 minutes).

## 0. Auth

```bash
export ASC_KEY_ID="YOUR_KEY_ID"
export ASC_ISSUER_ID="YOUR_ISSUER_ID"
export ASC_KEY_PATH="$HOME/.appstoreconnect/private_keys/AuthKey_YOUR_KEY_ID.p8"
```

Keep the `.p8` file outside every repository. `xcrun altool` looks for
`AuthKey_<key id>.p8` in `./private_keys`, `~/private_keys`, `~/.private_keys` or
`~/.appstoreconnect/private_keys`, or in the directory set by `API_PRIVATE_KEYS_DIR`.

## 1. Upload a new binary

A rejection that needs a code or binary change needs a new build. A metadata-only
rejection can be resubmitted with the same build; skip to section 2.

- **iOS:** raise the build number (for Flutter the `+N` in `pubspec.yaml` `version: X.Y.Z+N`),
  archive and upload with Xcode or `xcrun altool --upload-app`.
- **macOS:** raise `CFBundleVersion`, build the signed `.pkg`, then
  `xcrun altool --upload-package <pkg> --type macos --apiKey $ASC_KEY_ID --apiIssuer $ASC_ISSUER_ID --apple-id <app id> --bundle-id <bundle id> --bundle-version <N> --bundle-short-version-string <X.Y.Z>`
  (add `--asc-provider <provider id>` if your account belongs to several teams).
- Poll `GET /v1/builds?filter[app]=<app id>&filter[version]=<N>&filter[preReleaseVersion.version]=<X.Y.Z>&filter[preReleaseVersion.platform]=IOS`
  (or `MAC_OS`) until `processingState` is `VALID` before attaching it.

## 2. Version prerequisites

- **Export compliance:** `PATCH /v1/builds/<id>` with
  `{"data":{"type":"builds","id":"<id>","attributes":{"usesNonExemptEncryption":false}}}`
  only if the app uses no encryption or only exempt encryption (for example HTTPS);
  otherwise answer Apple's export compliance questions. While the value is unset,
  attaching the build fails with `409 ENTITY_ERROR.ATTRIBUTE.REQUIRED`.
- **What's New:** for an update (not the first version), `whatsNew` must be set on
  **every** `appStoreVersionLocalization`. One missing non-default locale blocks the submission.
- **Age rating:** read the app's `ageRatingDeclaration` before each submission and
  answer every question Apple has added since the last one. Never submit with a
  question unset.

## 3. IAP completeness: the 2.1(b) rejection

**Every In-App Purchase and subscription the app defines must be either in the review
submission or already `WAITING_FOR_REVIEW` / `APPROVED`.** One product left in
`READY_TO_SUBMIT` or `MISSING_METADATA` triggers a Guideline 2.1(b) App Completeness
rejection ("In-App Purchase products have not been submitted").

Never build a partial cart by hand. Run this sequence and stop on the first error:

1. Find the single editable `appStoreVersion` of the target platform and version string
   (`GET /v1/apps/<id>/appStoreVersions?filter[platform]=IOS&filter[versionString]=<X.Y.Z>`,
   or `MAC_OS`; state `PREPARE_FOR_SUBMISSION`, `DEVELOPER_REJECTED`, `REJECTED` or
   `METADATA_REJECTED`). If there is not exactly one, stop.
2. Attach the newest `VALID` build of that version:
   `PATCH /v1/appStoreVersions/<id>/relationships/build`. Read it back.
3. If a `reviewSubmission` for this app is in `UNRESOLVED_ISSUES` and contains this
   version, read its items. Fix or replace the rejected items and keep accepted ones.
   Cancel it (`PATCH /v1/reviewSubmissions/<id>` with `canceled: true`) only to withdraw
   it, then wait until it is released.
4. List all products: `GET /v1/apps/<id>/inAppPurchasesV2` and every
   `subscriptionGroup` with its `subscriptions` (paginate). Any product in
   `MISSING_METADATA` or another non-submittable state that the build offers → fix it
   (sections 4–6) first. The first IAP or subscription of an app must be submitted
   together with an app version; if the API refuses to add it, add it on the version
   page in App Store Connect.
5. Create a `reviewSubmission` (`POST /v1/reviewSubmissions`, platform `IOS` or `MAC_OS`).
6. Add one `reviewSubmissionItem` per piece (`POST /v1/reviewSubmissionItems` with the
   `reviewSubmission` relationship plus one item relationship): the app version, the
   draft version of every ready IAP and subscription and, where needed, the
   subscription group version (5.5).
7. Read the items back and compare them with the expected list by ID.
8. Submit: `PATCH /v1/reviewSubmissions/<id>` with `submitted: true`.

Decide the release type before step 8 and set it on the version
(`releaseType`: `MANUAL`, `AFTER_APPROVAL` or `SCHEDULED` with `earliestReleaseDate`).

## 4. IAP metadata (why an IAP is MISSING_METADATA)

A consumable or non-consumable needs all of:

1. Localization: `name` up to 30 and `description` up to 45 characters.
2. A price schedule (`POST /v1/inAppPurchasePriceSchedules`).
3. **Availability:** `POST /v1/inAppPurchaseAvailabilities` with
   `availableInNewTerritories` and the territories where you sell it
   (`GET /v1/territories?limit=200`). Without it the IAP stays `MISSING_METADATA`
   even with localization, price and screenshot set.
4. A review screenshot (section 6).

## 5. Subscriptions (extra requirements)

1. Localization with `name` **and** `description`; a missing description means `MISSING_METADATA`.
2. A price in **every** territory where it is available. A US-only price for a
   worldwide subscription means `MISSING_METADATA`. Get the
   equalized price points for your base price via
   `GET /v1/subscriptionPricePoints/<id>/equalizations` and post them as `subscriptionPrices`.
3. Availability: `POST /v1/subscriptionAvailabilities` with the territories where you sell it.
4. A localization on the subscription group (on its draft `subscriptionGroupVersion`
   when the group uses versions).
5. **Group version in the submission:** for the first subscription of a never-approved
   group, the review submission must also contain the `subscriptionGroupVersion` item,
   otherwise submit fails with `409 SUBSCRIPTION_SUBMISSION_REQUIRES_GROUP_VERSION`.
6. A review screenshot (section 6).

`reviewSubmissionItem` relationship keys: `appStoreVersion`, `inAppPurchaseVersion`,
`subscriptionVersion`, `subscriptionGroupVersion`. Not `inAppPurchase` or
`subscription` (those fail with `RELATIONSHIP.UNKNOWN`).

## 6. Review screenshot is not the promo image

Two different slots with different size rules:

- **Review screenshot** ("Review Information"):
  `POST /v1/inAppPurchaseAppStoreReviewScreenshots` or
  `POST /v1/subscriptionAppStoreReviewScreenshots`. Takes app screenshot sizes
  (for example iOS `1290×2796`, macOS `1280×800`). Must be flat **RGB without alpha**;
  headless browser PNGs carry alpha, so flatten first.
- **Promo image** (optional): `POST /v2/inAppPurchaseImages` or `POST /v2/subscriptionImages`.
  Exactly `1024×1024`. A screenshot posted here fails asynchronously with
  `IMAGE_INCORRECT_DIMENSIONS`.

Upload flow for both: reserve (POST with `fileName`, `fileSize`) → for each
`uploadOperations` entry, send the bytes from its `offset` and `length` to its `url`
with its `method` and headers → commit with `PATCH` and `uploaded: true` (the review
screenshot commit also takes `sourceFileChecksum`, the MD5) → poll
`assetDeliveryState` until `COMPLETE`.

**`IMAGE_INCORRECT_DIMENSIONS` on a correctly sized screenshot usually means the wrong
slot, not the wrong size.** Read the asset back (type, ID, error details) before retrying
other sizes; if it is a screenshot in the promo slot, upload it via the review screenshot
endpoint and delete that promo asset.

## 7. Verify after submit

The `appStoreVersion`, the `reviewSubmission` and every submitted IAP and subscription
must be `WAITING_FOR_REVIEW`; products approved earlier stay `APPROVED`. If a submit returns 409,
read `meta.associatedErrors`: it names the missing piece (group version, price,
availability).

## Gotchas index

| Symptom | Cause | Section |
|---|---|---|
| 2.1(b) rejection | an IAP was not in the submission | 3 |
| `IMAGE_INCORRECT_DIMENSIONS` | promo slot instead of review slot | 6 |
| IAP `MISSING_METADATA` | availability not posted | 4.3 |
| Subscription `MISSING_METADATA` | US-only price or no description | 5.1, 5.2 |
| `409 SUBSCRIPTION_SUBMISSION_REQUIRES_GROUP_VERSION` | group version missing | 5.5 |
| "Version is not ready to be submitted yet" forever | stuck `UNRESOLVED_ISSUES` submission | 3.3 |
| `RELATIONSHIP.UNKNOWN` on an item | wrong relationship key | 5 |
| build attach `409 ENTITY_ERROR.ATTRIBUTE.REQUIRED` | `usesNonExemptEncryption` unset | 2 |
