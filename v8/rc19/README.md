# WRGuide 8.0 RC1.9 – isolated preview only
- Base A1 original archive SHA-256 fe6554a8442d8ab51871715b3c477ba2f0a5c5be4c2cb1edce8af62cc090e99f.
- Main data baseline: 319e91a7aa958be7f2aa928d92a82f66342143b1 (7.3i v135). No 8.0 game data imported.
- Binary patch parts are verified before reconstruction. Original A1 archive and previously verified login and static-page Premium ad gate are preserved.
- Player Finder templates are readable here; build substitutes only the existing A1 preview publishable key. Preview site is noindex, CSP restricts network to test Supabase, no actual AdSense.
- SQL was applied only to wrguide-v8-members-test. Role tests ran in a rollback transaction. Do not use this migration against production. Run test-client.cjs after python v8/build_a1.py.
- Test preview URL is https://wild-rift-guide-git-v8-development-zk98.vercel.app/pages/players.html
- Cross-account browser sign-in and real device acceptance still required. Production release is forbidden without separate approval.
