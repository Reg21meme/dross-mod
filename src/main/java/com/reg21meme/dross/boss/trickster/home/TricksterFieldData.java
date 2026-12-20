package com.reg21meme.dross.boss.trickster.home;

import net.minecraft.core.HolderLookup;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import javax.annotation.Nullable;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.saveddata.SavedData;

/**
 * Remembers (in the world save) each Rotting Field's Lord of the Flock: which one he is, whether he was woken, whether it's
 * been tidied, and whether he was beaten: a beaten field stays empty for good (no respawn, like the other bosses'
 * homes). Saved as {@code data/dross_trickster_fields.dat} in the Overworld's save folder (the Overworld is always loaded). A
 * field is known by its id ({@link TricksterFieldSite#id()}, its middle column's chunk), which never changes.
 * <p>
 * {@code Fields}: a list of {@code Id}, {@code Boss} (his UUID, while he exists), {@code Awake}, {@code Beaten}
 * (true for good once he's beaten) and {@code Tidied}. A field nobody has been near has no entry. Server thread only.
 */
public final class TricksterFieldData extends SavedData
{
    private static final String NAME = "dross_trickster_fields";

    private final Map<Long, Entry> fields = new HashMap<>();

    private static final class Entry
    {
        @Nullable
        UUID boss;
        boolean awake;
        boolean beaten;
        boolean tidied;
    }

    static TricksterFieldData get(MinecraftServer server)
    {
        return server.overworld().getDataStorage().computeIfAbsent(new SavedData.Factory<>(TricksterFieldData::new, (tag, registries) -> TricksterFieldData.load(tag), null), NAME);
    }

    private static TricksterFieldData load(CompoundTag tag)
    {
        TricksterFieldData data = new TricksterFieldData();
        ListTag list = tag.getList("Fields", Tag.TAG_COMPOUND);
        for (int i = 0; i < list.size(); i++)
        {
            CompoundTag field = list.getCompound(i);
            Entry entry = new Entry();
            entry.boss = field.hasUUID("Boss") ? field.getUUID("Boss") : null;
            entry.awake = field.getBoolean("Awake");
            entry.beaten = field.getBoolean("Beaten");
            entry.tidied = field.getBoolean("Tidied");
            data.fields.put(field.getLong("Id"), entry);
        }
        return data;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries)
    {
        ListTag list = new ListTag();
        for (Map.Entry<Long, Entry> e : this.fields.entrySet())
        {
            Entry entry = e.getValue();
            CompoundTag field = new CompoundTag();
            field.putLong("Id", e.getKey());
            if (entry.boss != null)
            {
                field.putUUID("Boss", entry.boss);
            }
            field.putBoolean("Awake", entry.awake);
            field.putBoolean("Beaten", entry.beaten);
            field.putBoolean("Tidied", entry.tidied);
            list.add(field);
        }
        tag.put("Fields", list);
        return tag;
    }

    private Entry entry(long field)
    {
        return this.fields.computeIfAbsent(field, id -> new Entry());
    }

    @Nullable
    private Entry find(long field)
    {
        return this.fields.get(field);
    }

    // ---------------------------------------------------------------- reading

    /** The field's Lord of the Flock (living, lying dead, or not loaded), or null if it has none now. */
    @Nullable
    UUID boss(long field)
    {
        Entry entry = find(field);
        return entry == null ? null : entry.boss;
    }

    boolean awake(long field)
    {
        Entry entry = find(field);
        return entry != null && entry.boss != null && entry.awake;
    }

    boolean beaten(long field)
    {
        Entry entry = find(field);
        return entry != null && entry.beaten;
    }

    boolean tidied(long field)
    {
        Entry entry = find(field);
        return entry != null && entry.tidied;
    }

    // ---------------------------------------------------------------- changes

    /** A new boss has appeared in the field: he's its boss now, dormant, not beaten. */
    void setBoss(long field, UUID boss)
    {
        Entry entry = entry(field);
        entry.boss = boss;
        entry.awake = false;
        entry.beaten = false;
        setDirty();
    }

    /** A boss of the field who had been forgotten turned up again before a new one appeared: he's its boss again. */
    void adoptBoss(long field, UUID boss)
    {
        entry(field).boss = boss;
        setDirty();
    }

    void noteAwake(long field, boolean awake)
    {
        Entry entry = find(field);
        if (entry != null && entry.boss != null && entry.awake != awake)
        {
            entry.awake = awake;
            setDirty();
        }
    }

    /** The field's boss was beaten: it stays empty for good. */
    void recordDefeat(long field)
    {
        Entry entry = entry(field);
        if (!entry.beaten || entry.awake)
        {
            entry.beaten = true;
            entry.awake = false;
            setDirty();
        }
    }

    /** The field's boss is gone (his body vanished, or he was removed): only whether he was beaten is kept. */
    void forgetBoss(long field)
    {
        Entry entry = find(field);
        if (entry != null && entry.boss != null)
        {
            entry.boss = null;
            entry.awake = false;
            setDirty();
        }
    }

    void setTidied(long field)
    {
        Entry entry = entry(field);
        if (!entry.tidied)
        {
            entry.tidied = true;
            setDirty();
        }
    }

    /** Tests: the field as if nobody had ever been near it (no boss, never beaten, not tidied). */
    void resetForTests(long field)
    {
        if (this.fields.remove(field) != null)
        {
            setDirty();
        }
    }
}
