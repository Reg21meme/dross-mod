# Brief for an agent fixing its area's compile errors (the 1.21.1 port, stage 1b-1d)

The Dross mod (Minecraft Forge mod, `CLAUDE.md`) is being ported from Minecraft 1.20.1 / Forge 47 to **Minecraft
1.21.1 / Forge 52.1.22 / GeckoLib 4.9.6 / Java 21** (`PORT_PLAN.md`). Stage 1a is done: the build, the mechanical
scripts (`tools/port/`) and the shared core compile. What's left are compile errors in each area's own code. You fix
the ones in **your files only** (your task lists them), so the project compiles again.

## How to compile and see your errors
In Git Bash, from your folder (a git worktree of the branch `port-1.21.1`):

    export JAVA_HOME="/c/Program Files/Eclipse Adoptium/jdk-21.0.13.10002-hotspot"
    ./gradlew.bat compileJava --console=plain > build_port.log 2>&1
    grep ': error:' build_port.log | grep -E '<your paths, backslashes as \\\\>' | wc -l

- `build.gradle` already reports every error (`-Xmaxerrs`). Other areas' errors stay in the log: ignore them.
- **javac finds some errors only after earlier ones are fixed** (in the same file or in files that use yours), so
  compile again after each round of fixes until your files show none.
- A compile takes a few minutes. Run it in the background (`run_in_background`) if you have other edits to make
  meanwhile, but never run two Gradle builds in the same folder at once.
- Never run the game, `runClient` or the GameTests: compiling is all this stage needs.
- Make your edits as small, targeted Edit calls (not whole-file rewrites): big writes have stalled agents before.

## Looking up the 1.21.1 API
Don't guess a signature: check it.
- Minecraft + Forge, with Mojang names: `C:/Users/jareg/.gradle/caches/forge_gradle/minecraft_user_repo/net/minecraftforge/forge/1.21.1-52.1.22_mapped_official_1.21.1/forge-1.21.1-52.1.22_mapped_official_1.21.1.jar`
  Use `"/c/Program Files/Eclipse Adoptium/jdk-21.0.13.10002-hotspot/bin/javap" -cp <that jar> net.minecraft.world.entity.Mob`
  (add `-p` for protected/private members).
- Forge's own source: `C:/Users/jareg/.gradle/caches/forge_gradle/maven_downloader/net/minecraftforge/forge/1.21.1-52.1.22/forge-1.21.1-52.1.22-sources.jar` (unzip what you need into your scratchpad).
- GeckoLib 4.9.6 (no sources published; javap): `C:/Users/jareg/.gradle/caches/forge_gradle/deobf_dependencies/software/bernie/geckolib/geckolib-forge-1.21.1/4.9.6_mapped_official_1.21.1/geckolib-forge-1.21.1-4.9.6_mapped_official_1.21.1.jar`

## Already done by the scripts (don't undo; follow the same pattern)
- `ResourceLocation.fromNamespaceAndPath(ns, path)` / `ResourceLocation.parse(s)`.
- GeckoLib: `software.bernie.geckolib.core.*` packages moved up (`software.bernie.geckolib.animation.*`,
  `.animatable.*`); render methods (`preRender`, `postRender`, `actuallyRender`, `renderRecursively`, `reRender`,
  `renderCube`, `renderCubesOfBone`, `renderChildBones`, `renderFinal`, `createVerticesOfQuad`) take one packed ARGB
  `int colour` where they took `float red, green, blue, alpha`. A method that used the floats rebuilds them from
  `colour` with `FastColor.ARGB32.red(colour) / 255f` etc.; pass `FastColor.ARGB32.colorFromFloat(a, r, g, b)` when
  calling with floats.
- `defineSynchedData(SynchedEntityData.Builder builder)` with `builder.define(...)`.
- Saved data: `save(CompoundTag, HolderLookup.Provider)` and `new SavedData.Factory<>(...)`.
- `finalizeSpawn(level, difficulty, spawnType, groupData)` (no CompoundTag); `ForgeEventFactory.onFinalizeSpawn` too.
- Structures, placements, processors, placement modifiers and tree decorators use `MapCodec`.
- Step height: `getAttribute(Attributes.STEP_HEIGHT).setBaseValue(...)`; running goals:
  `getAvailableGoals().stream().filter(WrappedGoal::isRunning)`; `getDefaultDimensions(Pose)` (getDimensions is final).
- Attribute modifier ids are `ResourceLocation`s (`AttributeModifier(ResourceLocation id, double, Operation)`,
  `removeModifier(ResourceLocation)`); operations `ADD_VALUE`, `ADD_MULTIPLIED_BASE`, `ADD_MULTIPLIED_TOTAL`.
- Data folders are singular (`data/dross/loot_table`, `recipe`, `advancement`, `structure`, `tags/block|item|entity_type`)
  and shared tags are `c:` (not `forge:`). A Java string pointing at an old folder (`"loot_tables/..."`,
  `"structures/..."`) must change too.
- The `dross:quest` network channel is on Forge 1.21's `ChannelBuilder`; handlers take `CustomPayloadEvent.Context`.

## Common 1.21 changes you'll meet (check each in javap)
- Item NBT is gone: `stack.getTag()/getOrCreateTag()` → data components. For the mod's own small per-item values use
  `DataComponents.CUSTOM_DATA` (`CustomData.update(...)`, `stack.get(DataComponents.CUSTOM_DATA)`), keeping the same
  keys, unless a vanilla component fits exactly (e.g. `DataComponents.BLOCK_STATE` for block state on an item).
- Effects are `Holder<MobEffect>`: `MobEffects.X` are already holders; the mod's own effects from `DeferredRegister`
  need `RegistryObject#getHolder().get()` (or `Holder` from the registry). Same for enchantments (data-driven: look up
  `Holder<Enchantment>` from `level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT).getOrThrow(Enchantments.X)`).
- `Block.use(...)` → `useWithoutItem(state, level, pos, player, hit)` and/or `useItemOn(stack, state, level, pos,
  player, hand, hit)` returning `ItemInteractionResult`.
- `appendHoverText(stack, Item.TooltipContext, tooltip, flag)`; `getUseDuration(stack, entity)`; `isPathfindable(state, type)`.
- `dropCustomDeathLoot(ServerLevel, DamageSource, boolean)`; `getBaseExperienceReward()`; `setSecondsOnFire` →
  `igniteForSeconds(float)`; `getDefaultGravity()` (double); `canChangeDimensions(Level from, Level to)`.
- Riding: `getPassengersRidingOffset` / `positionRider` changed to attachment points (`getPassengerAttachmentPoint`).
- `EntityDimensions` fields are record accessors (`width()`, `height()`); eye height comes from
  `EntityType.Builder.eyeHeight(...)` or `EntityDimensions.withEyeHeight` (no `getStandingEyeHeight` override).
- Rendering: `VertexConsumer.addVertex(...).setColor(...).setUv(...).setOverlay(...).setLight(...).setNormal(...)`
  (no `endVertex()`); `RenderSystem`/shader names may have moved.
- GameTests: `GameTestHelper.makeMockPlayer(GameType)`; `ServerPlayer` and `PlayerList.placeNewPlayer` take a
  `CommonListenerCookie`/`ClientInformation`. If many tests share one helper that breaks the same way, fix the helper.
- Teleporting: `PortalInfo`/`ITeleporter` are replaced by `DimensionTransition` and `Entity.changeDimension(DimensionTransition)`.

## Rules
1. **Only your files.** The shared core (`registry/`, `Dross.java`, `DrossColors`, `DrossConfig`, `DrossWorldSettings`,
   `boss/BossRules`, `DrossBoss`, `BossScale`, `quest/oracle/QuestNetwork`, `quest/DrossAdvancements`) and other
   areas' files are not yours: if you need a change there, don't make it, write it in your report as "Needs from core:".
2. **Keep the behaviour exactly as it is.** This is a port, not a redesign: same numbers, same moves, same looks. When
   1.21 truly can't do something the old way, do the closest equivalent and put a `// PORT: ...` comment saying what
   changed and why, and list it in your report.
3. Never delete a test or comment one out to make it compile. A test that needs a real rework: fix it as well as you
   can and mark it `// PORT:`.
4. **Commit your work** on your worktree's branch when your files compile (and at good points before that), with a
   message starting "Port 1b (<your area>): ...". Don't push. Don't merge.
5. Finish with a report: how many errors your files had and have now, anything you changed in behaviour (the
   `// PORT:` list), anything you need from core or another area, and your last commit's id.
