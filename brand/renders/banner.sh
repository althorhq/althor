#!/usr/bin/env bash
# X banners for Althor: 1536x512 renders, cropped to 1500x500 later. No text anywhere.
cd "$(dirname "$0")"
STYLE="ultra wide cinematic panorama, photorealistic, fine detail, soft volumetric light, sharp focus, no text, no letters, no numbers, no logo, no watermark, no people"
P1="a colossal white marble statue of the goddess Athena standing above a sea of clouds, holding a large golden balance scale, one pan holds a glowing crescent moon and the other holds a rising sun, the scale perfectly level, behind her a classical marble stock exchange colonnade on a cliff, half of the sky deep night with stars on the left and warm dawn on the right, thin golden light trails rising like a price chart through the clouds"
P2="a marble Greek temple floating above clouds at the boundary between night and dawn, inside the temple a giant golden clock mechanism with gears and a sundial, a marble Athena statue with a crested helmet guarding the steps, golden coins drifting slowly in the air, distant cypress trees and a pale full moon, left side starry navy night, right side peach sunrise"
P3="an ancient marble colonnade bridge stretching across a sea of clouds from a moonlit night side on the left to a golden sunrise side on the right, along the bridge rows of marble pedestals carrying small glowing golden ingots and coins, a tall marble Athena statue with a crested helmet and an owl on her shoulder standing at the center of the bridge, a big pale moon and a rising sun in the same sky"
i=0; for P in "$P1" "$P2" "$P3"; do i=$((i+1))
  [ -f banner-$i.png ] && continue
  ~/.local/bin/mflux-generate-flux2 --model mflux-community/flux2-klein-4b-mflux-q4 --base-model flux2-klein-4b --steps 8 --width 1536 --height 512 --seed $((40+i)) --prompt "$P, $STYLE" --output banner-$i.png >/dev/null 2>&1 && echo "done $i" || echo "FAIL $i"
done
echo ALL-DONE
