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
Never print or save the JWT or the private key; pass the Authorization header to curl
on stdin (`-H @-`) and send it only to `api.appstoreconnect.apple.com`, not to upload URLs.

## 1. Upload a new binary

A rejection that needs a code or binary change needs a new build. A metadata-only
rejection can be resubmitted with the same build; skip to section 2.

- **iOS:** raise the build number (for Flutter the `+N` in `pubspec.yaml` `version: X.Y.Z+N`),
  archive and upload with Xcode or `xcrun altool --upload-app`.
- **macOS:** raise `CFBundleVersion`, build the signed `.pkg`, then
  `xcrun altool --upload-package <pkg> --type macos --apiKey $ASC_KEY_ID --apiIssuer $ASC_ISSUER_ID --apple-id <app id> --bundle-id <bundle id> --bundle-version <N> --bundle-short-version-string <X.Y.Z>`.
- Poll `GET /v1/builds?filter[app]=<app id>&filter[version]=<N>&filter[preReleaseVersion.version]=<X.Y.Z>&filter[preReleaseVersion.platform]=IOS`
  (or `MAC_OS`) until `processingState` is `VALID` before attaching it. On `FAILED` or `INVALID`,
  stop and report it.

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

**Every In-App Purchase and subscription the submitted build offers must be either in
the review submission or already `WAITING_FOR_REVIEW` / `APPROVED`.** Use this one list
of products offered by the build for the metadata fixes, the cart and the verification;
drafts the build does not offer can stay out. One product left in
`READY_TO_SUBMIT` or `MISSING_METADATA` triggers a Guideline 2.1(b) App Completeness
rejection ("In-App Purchase products have not been submitted").

Never build a partial cart by hand. Run this sequence and stop on the first error.
Cancel (step 5) or submit (step 9, API or web interface) only after the user confirms:

1. Find the single editable `appStoreVersion` of the target platform and version string
   (`GET /v1/apps/<id>/appStoreVersions?filter[platform]=IOS&filter[versionString]=<X.Y.Z>`,
   or `MAC_OS`; state `PREPARE_FOR_SUBMISSION`, `DEVELOPER_REJECTED`, `REJECTED` or
   `METADATA_REJECTED`). If there is not exactly one, stop.
2. If you uploaded a new binary, attach that `VALID` build:
   `PATCH /v1/appStoreVersions/<id>/relationships/build`, then read it back. For a
   metadata-only resubmission keep the build that is already attached. Decide the
   release type and set it on the version (`releaseType`: `MANUAL`, `AFTER_APPROVAL` or
   `SCHEDULED` with `earliestReleaseDate`).
3. Match the product IDs the build offers (from its code) against `productId` in
   `GET /v1/apps/<id>/inAppPurchasesV2` and every `subscriptionGroup` with its
   `subscriptions` (paginate). If one is missing there, stop. Leave products that are
   already approved or in review as they are. For each other product, and its group where
   5.5 applies, resolve the editable draft version (read its versions; create one if none
   is editable) and use these version IDs for localizations, screenshots and review items.
   Any product in `MISSING_METADATA` or another non-submittable state → fix it
   (sections 4–6) first.
4. **First item of each type** (consumable, non-consumable, auto-renewable or
   non-renewing subscription): Apple requires it to be submitted together with a new
   app version in App Store Connect. After step 5, select it and the other drafts
   from step 3 on the version page in the App Store Connect web interface and add the
   version for review there instead of steps 6 and 7. Do step 8 before you submit there.
5. **Existing submission in `UNRESOLVED_ISSUES`** that contains this version: read its
   items and compare them with the list in step 7. You can't add items to it, and a
   removed item can't be added back. If nothing is missing, fix the rejected items
   (remove one only if the build no longer offers it), keep the accepted ones and resubmit
   that same submission (steps 8 and 9); if you only removed items, there is nothing to
   resubmit. If an item is missing, cancel the submission
   (`PATCH /v1/reviewSubmissions/<id>` with `canceled: true`), repeat step 3 and continue
   with step 6, adding the full list.
6. Otherwise create a `reviewSubmission` (`POST /v1/reviewSubmissions`, platform `IOS`
   or `MAC_OS`).
7. Add one `reviewSubmissionItem` per piece (`POST /v1/reviewSubmissionItems` with the
   `reviewSubmission` relationship plus one item relationship): the app version and
   every draft version from step 3, including the subscription group version where 5.5
   applies.
8. Read the items back and compare them with the expected list by ID. Show the user the
   version, products, prices and release type and wait for their confirmation.
9. Submit: `PATCH /v1/reviewSubmissions/<id>` with `submitted: true`, or in the
   web interface for step 4.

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
4. A localization on the draft `subscriptionGroupVersion` of the group.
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
`assetDeliveryState` until `COMPLETE` (review screenshot) or `state` until
`PREPARE_FOR_SUBMISSION` (promo image). On `FAILED`, stop and report it.

**`IMAGE_INCORRECT_DIMENSIONS` on a correctly sized screenshot usually means the wrong
slot, not the wrong size.** Read the asset back (type, ID, error details) before retrying
other sizes; if it is a screenshot in the promo slot, upload it via the review screenshot
endpoint and delete that promo asset.

## 7. Verify after submit

Read back the submitted version IDs. The `appStoreVersion`, the `reviewSubmission` and
every submitted IAP and subscription version must be `WAITING_FOR_REVIEW` (or a later
review state such as `IN_REVIEW`); products approved earlier stay `APPROVED`. If a submit returns 409,
read `meta.associatedErrors`: it names the missing piece (group version, price,
availability). If a resubmission lacks an item, cancel it as in 3.5.

## Gotchas index

| Symptom | Cause | Section |
|---|---|---|
| 2.1(b) rejection | an IAP was not in the submission | 3 |
| `IMAGE_INCORRECT_DIMENSIONS` | promo slot instead of review slot | 6 |
| IAP `MISSING_METADATA` | availability not posted | 4.3 |
| Subscription `MISSING_METADATA` | US-only price or no description | 5.1, 5.2 |
| `409 SUBSCRIPTION_SUBMISSION_REQUIRES_GROUP_VERSION` | group version missing | 5.5 |
| "Version is not ready to be submitted yet" forever | stuck `UNRESOLVED_ISSUES` submission | 3.5 |
| `RELATIONSHIP.UNKNOWN` on an item | wrong relationship key | 5 |
| build attach `409 ENTITY_ERROR.ATTRIBUTE.REQUIRED` | `usesNonExemptEncryption` unset | 2 |
