W = ['white','cream','gold','red','blue','green-multi','gold-blue','ivory','black']
SHEETS = [
 ('bee28321','saint-symbols',False,[
  'shamrock brigid-cross basket-roses rose crown-of-thorns crucifix-roses rose-wreath flaming-heart-arrow ring-jewel basket-fruit-flowers',
  'stag-cross bucket-pouring crossed-candles windlass broken-chains deer millstone comb anchor plough',
  'flag-fleur-de-lis banner-red-cross shield-red-cross fleur-de-lis-sceptre crown-of-thorns-2 axe-in-stump shield-eagle church anvil vase',
  'crozier patriarchal-cross medal-saint cord-knot scapular rosary ihs-sunburst crucifix-dark illuminated-book skull',
  'veronica-veil cross-botonnee hammer basket-bread greyhound crab-cross ship money-bag reliquary crucifix-tall']),
 ('289c6464','birds-beasts',False,[
  'dove crow raven sparrow swallow owl eagle bird-flying-blue bird-flying-red bird-flying-dark',
  'rooster hen chick duck goose swan peacock pelican heron stork',
  'fish dolphin whale sea-monster eel fish-2 tuna sea-horse merman sea-serpent',
  'snake-green snake-spotted lizard frog tortoise scorpion grasshopper bee ladybird dragonfly',
  'dragon griffin unicorn cockatrice winged-lion winged-beast pegasus sphinx wyvern griffin-white']),
 ('d6492302','animals',False,[
  'horse-white-caparison horse-red donkey-blue donkey-cream horse-red-caparison horse-brown horse-cream-saddle horse-blue-caparison mule-brown',
  'sheep ram lamb sheep-2 goat-blue goat-white ram-orange sheep-3 goat-black',
  'ox-red ox-blue calf cow-brown ox-blue-2 bull-curled-horns cow-spotted bull-black boar',
  'dog-yellow wolf-grey fox wolf-blue cat-cream cat-black rabbit-white hare-brown rabbit-grey hare-leaping',
  'lion bear doe stag fawn-lying camel elephant']),
 ('024dc508','wings',False,[' '.join(f'wing-{s}-{c}' for c in W) for s in ['spread-a','spread-b','folded-a','folded-b']]),
 ('c5f39d9d','liturgy-passion',False,[
  'cross crucifix orthodox-cross processional-cross rosary chalice bowl monstrance censer ciborium',
  'crown-of-thorns nails hammer spear sponge-on-reed veronica-veil veronica-veil-framed thirty-silver rooster purple-robe',
  'tablets-of-law ark-of-covenant burning-bush bronze-serpent shofar golden-calf sling stone basket-loaves incense-altar',
  'keys-crossed sword scallop-shell staff crozier papal-tiara mitre lily palm gospel-book',
  'wheel gridiron arrows tower pincers-tooth ointment-jar church skull crown halo']),
 ('77379407','weapons-tools',False,[
  'sword-gold sword-blue dagger-red spear halberd axe mace war-hammer bow crossbow',
  'shield-round shield-roman shield-cross shield-lion arrows quiver chain shackles rope ladder',
  'hammer saw chisel pincers anvil-stump spade pickaxe scythe sickle mattock',
  'shepherd-crook staff fishing-rod net oar anchor saddle bridle horseshoe whip',
  'amphora mortar-pestle scroll-roll scales telescope compass-rose trumpet lute harp drum']),
 ('8979136c','household',False,[
  'amphora jug bucket barrel cup goblet bowl plate cauldron frying-pan',
  'bread fish grapes apple figs olives cheese wheat-sheaf basket-food roast-chicken',
  'book-closed book-open scroll quill inkwell letter-sealed wax-seal writing-slate abacus hourglass',
  'purse-red coins sack basket satchel box chest-blue casket-open necklace ring',
  'candle oil-lamp lantern torch broom mirror comb scissors towel-folded blanket']),
 ('499bad2c','architecture-furniture',True,[
  'arch-round-red arch-round arch-round-cream arch-round-blue column column-twisted arch-pointed-red arch-gothic-vault arch-tracery arcade capital',
  'door-wood door-iron-hinges door-blue door-red door-pointed window-lancet window-double window-quatrefoil window-shutters window-barred grille',
  'stairs-straight stairs-railing stairs-spiral steps fireplace oven altar pulpit niche-statue',
  'throne chair chair-carved folding-stool bench bishops-throne stool table-draped lectern table',
  'bed-canopy bed bed-low cradle wardrobe bookshelf chest chest-fleur-de-lis cabinet cabinet-gothic']),
 ('9683edc9','water',False,[
  'water-calm water-calm-2 waves-small waves-curl wave-crest-double wave-big water-calm-3 waves-medium waves-foam waves-storm',
  'water-flat river river-banks river-banks-2 river-banks-path pond pond-reeds pond-grass pond-small pond-green',
  'waterfall-cliff waterfall-rocks waterfall-arch waterfall-wide spring-grotto fountain fountain-tiered well font-cross basin-octagonal',
  'shore-sand shore-rocks sea-rocks-peaks shore-grass shore-trees island-trees island-wood island-tree cliff-tower cliff',
  'splash foam-surf spray ripples whirlpool surf-big parted-sea parted-sea-path wave-curl-big splash-small']),
 ('1f2c1f65','trees-plants',False,[
  'tree-oak tree-umbrella tree-fruit cypress tree-clusters tree-blue tree-red-blossom tree-veined tree-yellow tree-leaf',
  'olive palm cypress-slim palm-2 olive-2 tree-round cypress-2 tree-blue-2 palm-red tree-broad',
  'fir fir-2 fir-ornate fir-sparse fir-3 tree-bare tree-bare-gnarled tree-bare-2 tree-buds tree-sapling',
  'bush bush-berries tulips thorn-bush plant-blue bush-2 holly rose-bush vine-grapes vine-scroll',
  'flowers-white flowers-blue flower-red grass iris iris-2 wheat clover flower-red-2 lily']),
 ('e70389b4','mountains-rocks',True,[
  'mountain-snow-blue mountain-red peaks-blue mountain-green-snow peaks-stone mountain-blue-banded mountain-red-double mountain-snow-blue-2 mountain-green-path mountain-snow-blue-3',
  'rock-boulder rock-block rocks-round rock-spires rock-slab boulders rock-pinnacles rock-arch rock-crag rock-mesa',
  'hill-green hill-terraced hill-plants hill-blue hill-green-2 hill-cypresses hill-trees hill-fields hill-cypresses-2 hill-ploughed',
  'dune dunes hill-red desert-crags dune-low mesa-low desert-rocky desert-grass hill-red-2 sand-mound',
  'cliff-grass cliff-grass-2 plateau plateau-2 crag cliff-terraced cliff-red cliff-wide rock-round cliff-3']),
 ('0cb7758f','castles-churches',False,[
  'wall-gate tower-red-roof tower-round wall-gate-2 gatehouse tower-blue-roof wall-arch tower-square castle-chapel wall-small',
  'castle-many-towers castle-on-rock castle-keep castle-blue castle-red castle-hill palace-blue castle-red-towers castle-flag castle-blue-2',
  'temple-red temple-blue rotunda-dome temple-steps church-romanesque cathedral-gothic church-tower basilica-blue cathedral-rose-window chapel',
  'cave cave-chapel tomb-rolling-stone rock-tomb cave-dwellings temple-tomb tholos dolmen pyramid cave-cross',
  'ruin-wall ruin-window ruin-arch column-fallen column column-broken aqueduct ruin-house ruin-tower ruin-column']),
 ('17ef87be','buildings-eras',False,[
  'house-simple hut-thatched house-tall house-stepped house-dome house-wood-porch temple-egyptian ziggurat palace-assyrian tower-crenellated',
  'villa-portico house-roman-arches temple-roman villa-tiered palace-arcades villa-cypresses basilica-roman palazzo-balcony temple-roman-2 house-roman',
  'house-half-timbered-blue house-half-timbered house-stone house-jettied tower-house house-stone-2 house-timbered-blue tower-crenellated-2 house-gabled guildhall',
  'palazzo-classical palazzo-baroque palace-blue-roof palazzo-balconies church-dome palazzo-plain town-hall-bell palazzo-red church-clock palazzo-arcades',
  'house-modern townhouse-balconies apartment-yellow apartment-block house-balcony house-garage apartment-tall factory apartment-modern warehouse']),
 ('6bba486c','houses-large',False,['house-porch house-blue-band manor-crenellated','house-half-timbered house-cluster church-bell-tower']),
 ('f7ef126a','ancient-large',False,['house-dome-awning temple-egyptian ziggurat-blue','villa-roman temple-greek villa-tower']),
]
