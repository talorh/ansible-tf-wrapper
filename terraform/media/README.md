# Images, Stream and Realtime

Resizes images, signs video links and relays calls through a firewall.

**Plan:** Images is on Free and Paid plans. Stream and Realtime are paid by use.

## Before you apply

- Upload a video to Stream first, and set `video_id`. Terraform can't upload one.

Then follow [how to run an example](../../docs/getting-started.md#run-a-stack).

## Good to know

- The Stream signing key and the Realtime key are stored in state.
- Make Stream live inputs, Realtime SFU apps and MoQ relays outside Terraform for now. [Provider 5.30 can't manage them](https://github.com/talorh/cloudflare-terraform/blob/81d761fe143a3961a9ea68f93eaefd004e1a2c2b/docs/coverage.md).

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_calls_turn_app` | Calls Write | `<account_id>/<key_id>` |
| `cloudflare_image` | Images Write | `<account_id>/<image_id>` |
| `cloudflare_image_variant` | Images Write | `<account_id>/<variant_id>` |
| `cloudflare_stream` | Stream Write | Can't be imported |
| `cloudflare_stream_audio_track` | Stream Write | Can't be imported |
| `cloudflare_stream_caption_language` | Stream Write | Can't be imported |
| `cloudflare_stream_download` | Stream Write | Can't be imported |
| `cloudflare_stream_key` | Stream Write | `<account_id>/<key_id>` |
| `cloudflare_stream_watermark` | Stream Write | Can't be imported |
| `cloudflare_stream_webhook` | Stream Write | Can't be imported |
| `cloudflare_web3_hostname` | Web3 Hostnames Write | `<zone_id>/<identifier>` |
<!-- table: end -->
