#!/usr/bin/env bash
# Own renders that replace the Althor template's images on althor.org. FLUX.2 klein via mflux, local.
cd "$(dirname "$0")"
G="no text, no letters, no numbers, no logo, no watermark"
SKETCH="monochrome light grey marble sculpture, soft studio light, pale grey paper background, thin geometric construction lines with small dots like an engineering diagram, one single thin bright orange accent line, elegant, minimal, highly detailed, $G"
SCENE="surreal classical landscape at golden dusk, white marble architecture above a sea of clouds, cypress trees, pale pink moon, warm soft light, photorealistic, cinematic, ultra detailed, $G"
r() { [ -f "$1.png" ] && return; ~/.local/bin/mflux-generate-flux2 --model mflux-community/flux2-klein-4b-mflux-q4 --base-model flux2-klein-4b --steps 8 --width $2 --height $3 --seed $4 --prompt "$5" --output "$1.png" >/dev/null 2>&1 && echo "done $1" || echo "FAIL $1"; }
r hero 896 896 7 "full body white marble statue of the goddess Athena wearing a crested Corinthian helmet, standing calmly, holding up a small golden pocket watch in her raised right hand, left hand resting on a round shield, flowing robes, classical sculpture, faint thin grey orbit circles behind her, isolated on a pure white background, soft shadows, photorealistic, $G"
r svc-weekend 1200 896 11 "a marble bust of a sleeping goddess resting her head on a stack of folded calendars, a small crescent moon carved beside her, $SKETCH"
r svc-recall 1200 896 12 "two marble hands passing a rolled scroll from one to the other like a relay baton, $SKETCH"
r svc-freeze 1200 896 13 "a marble statue of a thinker frozen in thin ice crystals, an hourglass at his feet, $SKETCH"
r svc-lien 1200 896 14 "a marble treasure chest locked with a heavy chain and padlock, a marble key floating above it, $SKETCH"
r case-nvda 1024 576 21 "a marble statue of a scholar on a cliff terrace holding a glowing lantern, a marble temple behind him, floating sheets of paper in the wind, $SCENE"
r case-tsla 1024 576 22 "a marble statue of a charioteer on a terrace overlooking a calm sea, lightning far on the horizon, marble columns, $SCENE"
r case-amzn 1024 576 23 "a long white marble aqueduct bridge crossing the clouds carrying small wooden crates, a marble statue resting beside it, $SCENE"
r about 1024 576 24 "a marble bank vault temple at night with a tall open bronze door glowing gold inside, stacks of gold coins on marble steps, a starry sky and a pale moon, $SCENE"
echo ALL-DONE
