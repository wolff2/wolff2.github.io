# Lumivexa daily publishing

The Lumivexa social action runs at 16:37 UTC (19:37 Istanbul). GitHub schedules may be delayed. Pushes only test and prepare assets. Use Actions → Lumivexa social → Run workflow → verify to check account identities. A manual publish consumes today's slot immediately.

Set these in Settings → Secrets and variables → Actions → Repository secrets. Adding the keys enables the corresponding next scheduled publish. Never commit tokens, send them in messages, or print them in logs.

* LUMIVEXA_FB_PAGE_TOKEN — Meta Page token for LumivexaStore (1552032271319348) with pages_manage_posts and pages_read_engagement. A personal token won't match. Use pages_show_list for Page discovery when needed.
* LUMIVEXA_IG_TOKEN — 60-day system-user token via Meta Unified Login for @lumivexastore with instagram_basic and instagram_content_publish. Renew before expiry and run verify. The workflow checks both the Instagram ID and username.
* LUMIVEXA_IG_USERNAME — exact intended account handle. Both IG secrets required. No linked Facebook account is used for this login method.

Remove a channel's token to pause it. Renew credentials before expiration. Verify checks account identity, not permission to publish. Check the first real post in Meta. Scheduled jobs do not repeat an item after an ambiguous error. Check the account before manually resolving any pending entry on social-state. Do not delete this branch. A red action needs review. Check GitHub scheduled workflow status if the public repository is inactive for 60 days.

The public social-state branch stores only padded 4:5 JPEGs and public delivery records (date, pin, status, post ID). Facebook uses original GitHub Pages images and tagged Etsy links. Instagram directs readers to the shop by name. Facebook skips the ten reserved Upload-Post days and items. Both queues are finite. Add new unique lumivexa-pin-N entries (N > 672) with matching pins/*.jpg and a supported shop URL in data/pins.json. Test with python3 scripts/test_social.py. New content is eligible immediately on social, independent of the Pinterest date. No repost loop.
