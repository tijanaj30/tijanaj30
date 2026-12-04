# Trajna pravila (od klijentkinje)

## Boje i rezolucija — za SVAKI video i SVAKU sliku
- Nikad ne menjaj boje originala i ne izbeljuj ih. iPhone snimci su HDR (HEVC 10-bit, BT.2020, HLG `arib-std-b67`): NE prebacuj u SDR (bez tonemap-a, bez LUT-a, bez "posvetljavanja").
- Izlaz ostaje HDR kao original: obrada u 16-bit RGB (rgb48) u HLG/BT.2020 prostoru, enkodovanje HEVC 10-bit (`libx265`, `yuv420p10le`, `colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc`, tagovi `-color_primaries bt2020 -color_trc arib-std-b67 -colorspace bt2020nc`).
- Grafiku (sRGB PNG) pre kompozicije pretvori u BT.2020 HLG tako da SDR bela = HLG referentna bela (~75% signala), da tekst ne "gori" i ne bude siv.
- Puna rezolucija originala (1080×1920 za vertikalne iPhone snimke), bez nepotrebnog smanjivanja.
- Slike: originalne boje i rezolucija, bez izbeljivanja.
- Proveri `ffprobe ... color_transfer` na svakom novom snimku.

## Paleta za Olujić reelove
- Tekst: bela + zlatna (ključne reči zlatne). NE ljubičasta/lavanda slova, NE šareno ("šareno jaje"). Ikonice bele/zlatne. Završna kartica: originalni logo sa crnim slovima na svetloj pozadini.
- Tekst nikad ne sme biti iste boje kao podloga (beli na belom itd.): tamna meka senka ili blagi tamni gradijent.

## Montaža po referencama
- Reference se ne kopiraju doslovno: prepoznaj gde priča gradi tenziju, gde je vrhunac, i tu stavi riser / klik / približavanje kadra. Ništa nasumično.
- Pre renderovanja pošalji kratak plan (vreme – rečenica – šta se dešava – zašto).
