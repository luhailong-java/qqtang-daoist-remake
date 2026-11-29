# Remaining native map family candidates

Existing Daoist chibi paintings are converted here; no new image generation. Source RGB is reference only. The original ZIP, programs and provided client are not executed or modified.

576 DIMG resources / 636 complete source positions exported. 198 resources / 232 positions meet the default technical gate. This gate preserves native opaque class and alpha>=8 envelope and excludes known semantic issues; it is not visual, geometry, state, lookup, timing or runtime acceptance.

exploration16005 retains only one representative painting for four source states and is not exported. No repeated representative frame is substituted. The other 16 sequences preserve every source position and source identical-pixel frame aliases.

Known semantic exclusions: treasure10005 source open chest is painted closed; machine13063 source circular gold top marker is painted as an exposed flame. The chest also fails the alpha-envelope gate. The marker source role remains unverified.

box14031 has a stale selectedFrameOffsetRaw=[0,2] in its unused historical representative metadata. The native source and complete candidate sequence retain frame offsets [0,19], [0,20], [0,19], [0,17], [0,20]. The old record remains unchanged and the discrepancy is listed in the plan.

Every item retains native declaration/frame dimensions, ordering, pixel mode, raw offsets, map element offsets, footprint and grid attributes. Only pixel planes change. Full registered density4 frames are uniformly downsampled with premultiplied-alpha LANCZOS and encoded to source mode3. No alpha crop or inventory fitting is performed by this converter.

377 resources carry native alpha/envelope warnings and are excluded. 370 resources retain artwork warnings. All warning strings, IDs, native paths and per-frame checks are listed in manifest.json and the conversion plan; none is cleared by export.

Alpha warning occurrences (per frame):

- `source-and-own-visible-alpha-envelope-differ`: 343
- `source-opaque-candidate-transparency-differs`: 137

Retained artwork warning occurrences (per resource):

- `all-tile-joins-await-validation`: 19
- `bank-mask-classification-needs-visual-comparison`: 12
- `classification-mask-visual-comparison-pending`: 6
- `classification-material-and-alpha-shape-await-visual-comparison`: 13
- `generated-visible-aspect-deviation-0.101-exceeds-0.100-review-required`: 2
- `generated-visible-aspect-deviation-0.102-exceeds-0.100-review-required`: 3
- `generated-visible-aspect-deviation-0.106-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.107-exceeds-0.100-review-required`: 2
- `generated-visible-aspect-deviation-0.108-exceeds-0.100-review-required`: 3
- `generated-visible-aspect-deviation-0.110-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.112-exceeds-0.100-review-required`: 2
- `generated-visible-aspect-deviation-0.114-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.117-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.118-exceeds-0.100-review-required`: 3
- `generated-visible-aspect-deviation-0.121-exceeds-0.100-review-required`: 3
- `generated-visible-aspect-deviation-0.128-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.135-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.136-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.142-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.145-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.148-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.152-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.154-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.160-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.163-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.173-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.178-exceeds-0.100-review-required`: 2
- `generated-visible-aspect-deviation-0.191-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.201-exceeds-0.100-review-required`: 2
- `generated-visible-aspect-deviation-0.205-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.234-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.244-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.261-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.323-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.343-exceeds-0.100-review-required`: 1
- `generated-visible-aspect-deviation-0.361-exceeds-0.100-review-required`: 1
- `ground-repeat-seam-and-full-square-coverage-not-verified`: 2
- `independent-offset-and-in-game-validation-required`: 4
- `internal-silhouette-and-original-map-render-unverified`: 45
- `line-classification-and-turf-joins-await-visual-validation`: 3
- `low-alpha edge fringe/speckle around upper and bottom edge pending alpha review`: 1
- `new grass master has small warm-yellow botanical accents; style/identity acceptance pending`: 6
- `original-map-geometry-and-in-game-validation-pending`: 271
- `soil master warm ochre tone versus source brown requires visual review`: 7
- `source pixel-stepped material boundary intentionally preserved; artistic smoothing not performed`: 6
- `source stepped region boundaries preserved, no artistic smoothing`: 7
- `source-advertisement-removed-from-surface-paint-not-map-geometry`: 1
- `source-circular-gold-top-marker-replaced-by-open-flame; source-role-unverified`: 1
- `source-id-lookup-and-render-anchor-unverified`: 271
- `source-image-id-and-client-anchor-unverified`: 52
- `source-open-chest-replaced-by-closed-chest`: 1
- `source-picture-alias-not-an-additional-model-generation`: 4
- `tile-seams-not-yet-accepted`: 12
- `tiled-seams-not-yet-accepted`: 6
- `unused-static-representative-metadata-differs; complete-sequence-registration-verified-separately`: 1
- `visible-proportions-differ-more-than-10-percent`: 7
- `water-caustic and ground texture joins await validation`: 7

The contacts directory contains paired source/candidate inspection sheets for all 16 families. Static inspection is not user acceptance or an in-client test. 2230 declared paint evidence files are recursively hashed, including sourceRecord donors, cross-family provenance, sequence batches, generation records, prompts and retained style references. Old absolute reference locations are rebound only to retained copies with the exact recorded SHA. Actual old model/quality fields remain as recorded; this conversion makes no new generation claim.

Reproduce using the Pillow-enabled project runtime:

```powershell
& 'C:\Users\luyua\.codex\runtimes\agent-sprite-forge\Scripts\python.exe' -B scripts/build-native-map-families.py --check
```

`--check` replays source verification, native encoding, PNG pixels and every output byte without writing. Installation must merge these selected native paths with the existing package, not replace the package with the pinned original. No original executable or binary archive belongs in public Git.
