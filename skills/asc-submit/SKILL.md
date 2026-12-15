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
export ASC_KEY_ID=<key id>
export ASC_ISSUER_ID=<issuer id>
export ASC_KEY_PATH=<path to AuthKey_<key id>.p8>
```

Keep the `.p8` file outside every repository. `xcrun altool` expects it in
`~/.appstoreconnect/private_keys/`.

## 1. Upload a new binary

Apple almost always requires a new build for a resubmission, even without code changes.

- **iOS:** raise the build number (for Flutter the `+N` in `pubspec.yaml` `version: X.Y.Z+N`),
  archive and upload with Xcode or `xcrun altool --upload-app`.
- **macOS:** raise `CFBundleVersion`, build the signed `.pkg`, then
  `xcrun altool --upload-package <pkg> --type macos --apiKey $ASC_KEY_ID --apiIssuer $ASC_ISSUER_ID --apple-id <app id> --bundle-id <bundle id> --bundle-version <N> --bundle-short-version-string <X.Y.Z>`.
- Poll `GET /v1/builds?filter[app]=<app id>&filter[version]=<N>` until
  `processingState` is `VALID` before attaching it.

## 2. Version prerequisites

- **Export compliance:** `PATCH /v1/builds/<id>` with
  `{"data":{"type":"builds","id":"<id>","attributes":{"usesNonExemptEncryption":false}}}`
  (when true for your app), otherwise attaching the build fails with
  `409 ENTITY_ERROR.ATTRIBUTE.REQUIRED`.
- **What's New:** `whatsNew` must be set on **every** `appStoreVersionLocalization`.
  One missing non-default locale blocks the submission.
- **Age rating:** read the app's `ageRatingDeclaration` before each submission and
  answer every question Apple has added since the last one. Never submit with a
  question unset.

## 3. IAP completeness: the 2.1(b) rejection

**Every In-App Purchase and subscription the app defines must be either in the review
submission or already `WAITING_FOR_REVIEW` / `READY_FOR_SALE`.** One product left in
`READY_TO_SUBMIT` or `MISSING_METADATA` triggers a Guideline 2.1(b) App Completeness
rejection ("In-App Purchase products have not been submitted").

Never build a partial cart by hand. Run this sequence and stop on the first error:

1. Find the single editable `appStoreVersion` (`GET /v1/apps/<id>/appStoreVersions`,
   state `PREPARE_FOR_SUBMISSION`, `DEVELOPER_REJECTED`, `REJECTED` or
   `METADATA_REJECTED`). If there is not exactly one, stop.
2. Attach the newest `VALID` build of that version:
   `PATCH /v1/appStoreVersions/<id>/relationships/build`. Read it back.
3. If a `reviewSubmission` for this app is stuck in `UNRESOLVED_ISSUES` and contains
   this version, cancel it (`PATCH /v1/reviewSubmissions/<id>` with `canceled: true`)
   and wait until it is released.
4. List all products: `GET /v1/apps/<id>/inAppPurchasesV2` and every
   `subscriptionGroup` with its `subscriptions` (paginate). Any product in
   `MISSING_METADATA` or another non-submittable state → fix it (sections 4–6) first.
5. Create a `reviewSubmission` (`POST /v1/reviewSubmissions`, platform `IOS` or `MAC_OS`).
6. Add one `reviewSubmissionItem` per piece: the app version, every ready IAP, every
   ready subscription and, where needed, the subscription group version (5.5).
7. Read the items back and compare them with the expected list by ID.
8. Submit: `PATCH /v1/reviewSubmissions/<id>` with `submitted: true`.

Decide the release type before step 8 and set it on the version
(`releaseType`: `MANUAL`, `AFTER_APPROVAL` or `SCHEDULED` with `earliestReleaseDate`).

## 4. IAP metadata (why an IAP is MISSING_METADATA)

A consumable or non-consumable needs all of:

1. Localization: `name` up to 30 and `description` up to 45 characters.
2. A price schedule (`POST /v1/inAppPurchasePriceSchedules`).
3. **Availability:** `POST /v1/inAppPurchaseAvailabilities` with
   `availableInNewTerritories: true` and the full territory list
   (`GET /v1/territories?limit=200`). Without it the IAP stays `MISSING_METADATA`
   even with localization, price and screenshot set.
4. A review screenshot (section 6).

## 5. Subscriptions (extra requirements)

1. Localization with `name` **and** `description`; a missing description means `MISSING_METADATA`.
2. A price in **every** territory. A US-only price means `MISSING_METADATA`. Get the
   equalized price points for your base price via
   `GET /v1/subscriptionPricePoints/<id>/equalizations` and post them as `subscriptionPrices`.
3. Availability: `POST /v1/subscriptionAvailabilities` with all territories.
4. A localization on the `subscriptionGroup`.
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
- **Promo image** (optional): `POST /v2/inAppPurchaseImages` or `subscriptionImages`.
  Exactly `1024×1024`. A screenshot posted here fails asynchronously with
  `IMAGE_INCORRECT_DIMENSIONS`.

Upload flow for both: reserve (POST with `fileName`, `fileSize`) → PUT the bytes to each
`uploadOperations` URL with its headers → `PATCH` with `uploaded: true` and
`sourceFileChecksum` (MD5) → poll `assetDeliveryState` until `COMPLETE`.

**`IMAGE_INCORRECT_DIMENSIONS` on a correctly sized image means the wrong slot, not the
wrong size.** Do not retry other sizes; use the review screenshot endpoint and delete
the stray promo image.

## 7. Verify after submit

All of these must be `WAITING_FOR_REVIEW`: the `appStoreVersion`, every IAP and
subscription the app defines, and the `reviewSubmission`. If a submit returns 409,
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
