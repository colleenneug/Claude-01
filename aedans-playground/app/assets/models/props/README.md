# Prop models

Things that are not people or guns (see `app/PropModels.h`): one folder per
prop, `<id>/body.glb` and its light copy `<id>/body_light.glb`. Modelled in
metres, front to +z, standing on y = 0; the game fits each to the size it
wants. Anything without a model keeps its boxes.

Scenery used many times over (the walls, cover, rocks: see below) also has
`<id>/body_many.glb`, a much lighter copy (about 2,000 triangles, 512 pixel
textures) drawn wherever it is repeated:

    gltfpack -i body_light.glb -o tmp.glb -si 0.16 -sa -noq -kn -km
    python3 tools/characters/shrink_textures.py tmp.glb body_many.glb 512

The levels' plain boxes are dressed as these automatically (Site.cpp
dressScenery, dressLayoutWalls; OpenWorld.cpp dressWorld), each model
stretched to its box so collision is unchanged:

- battle areas and routes, by the mission's `ground`: walls as `kourou_wall`,
  `pit_wall`, `cave_wall`, `glacier_wall` or `hangar_wall`; low walls as
  `sandbags`; blocks as `crate_stack`, `supply_pod`, `wrecked_car` or
  `rubble_pile`; pillars as `cradle_pillar` (rock on natural ground)
- the house's walls as `house_wall`, the Kourou hideout's as `hideout_wall`,
  the Cradle's as `cradle_wall` (posts as `cradle_pillar`); tall walls are
  built up in rows. The Cradle's and the hideout's stairs as `stairs_station`
  (it climbs toward its back, -z), their deck edges as `railing`; the
  house's `bath`, `bathroom_basin`, `kitchen_counter`, `kitchen_island`,
  `workbench`, `wardrobe`, `desk`, `bookshelf`, `dining_table`,
  `garage_shelves` and `fridge` (its box until the model comes), and its
  street's `street_lamp`s. The house's street cars and family car as
  `wrecked_car`, its boxes as `convoy_cargo`, the spare bed as `bed`, the
  town beyond as blocks of `city_building`
- open worlds: cliffs and mesas as `cave_wall` (`glacier_wall` on ice),
  boulders and hills as `rubble_pile` (ice on ice), spires as rock, ruins as
  `house_wall`, wrecks as `wrecked_car`, the dunes as `sand_dune`, the
  stairs up the mesas as `rock_steps` (it climbs toward its back, -z), the
  ruins' lamp posts as `street_lamp`;
  a landmark by the landing ground (`dropship`, `ice_outpost`,
  `mining_drill`, `radio_dish`), a `supply_pod` by each landing zone, and in
  craters a `cyber_lander` (Earth) or `alien_growth`

Where each one shows:

- `ammo_crate`, `health_pack`: the resupply along a route
- `data_core`: the cores you collect
- `throwing_dagger`: PHASE STEP's daggers; `hacking_disc`: SYSTEMS BREACH's disc
- `ship_kite`, `ship_heron`, `ship_marlin`, `ship_long_reach`: other players' ships in space (`ship_<ship id>`)
- `cradle_station`: the Cradle from outside
- `crew_counter`, `notice_board`: each crew post (Site.cpp addCrewPosts)
- `crate_stack`, `ship_cradle`, `vending_machine`: the Cradle (Stations.cpp)
- `crew_bench`, `cable_light`, `dropship`: the Kourou hideout (the dropship out on the flight line)
- `house_garage`: the house's garage
- `ambulance`, `wrecked_car`, `rubble_pile`, `city_building`, `school_field`,
  `hospital_corridor`, `jammer_mast`: the city missions (their `prop` lines)
- `bed`, `sofa`, `gun_lockbox`, `hall_light`: the house (Site.cpp buildHome)
- the collect objectives' items, by each mission's `core_model`: `flight_recorder`,
  `guidance_core`, `qualifier_chip`, `build_order`, `dock_manifest`,
  `medical_supplies`, `decoding_core`, `convoy_cargo` (else `data_core`)
- set pieces placed by a mission's `prop` lines (Content.h MissionProp): the
  launch pan (`launch_tower`, `orbital_transport`, `fuel_tank`, `sandbags`),
  `dam_wall`, `harbour_crane`, `harbour_dock`, `shipping_container`,
  `fish_stall`, `radio_dish`, `alien_growth`, `range_target`, `hangar_wall`,
  `glacier_wall`, `ice_outpost`, `lava_ground`, `excavation_wall`,
  `mining_drill`, `cave_wall`, `alien_forge`, `alien_gate`,
  `boss_arena_floor`, `pit_wall`, `flooded_deck`, `rock_arch`

Ready for later: `gauntlet`, `alien_ark`, `uplink_terminal`,
`hideout_gallery`, and the rest of the Cradle's building kit
(`cradle_floor`, `cradle_doorway`, `cradle_window`).

The 360-degree skies are in `assets/skies` (app/Skies.h), named by a
mission's `sky =` line; space uses `sky_cradle`.

A station part stands in for a prop by naming it (`Part::prop`, set with
`dressAsProp`): the box still collides, and is drawn only until the model loads.

The ground textures are in `assets/grounds` (app/Grounds.h): `<id>_color`,
`<id>_normal`, `<id>_mr` (roughness in green, metal in blue) and, for the
cave, `<id>_glow`. A mission's `ground =` line lays one over its floors,
repeating at its real size (pad, city, cobbles, snow, sand, clay, cave,
deck); the Cradle always has its deck plates.
