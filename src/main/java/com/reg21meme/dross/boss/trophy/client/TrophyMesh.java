package com.reg21meme.dross.boss.trophy.client;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;

/**
 * One trophy design's faces, baked once by {@code tools/trophies/bake.py} from its GeckoLib model in its held pose
 * (every boss trophy: the Cinder Colossus's, the Rat King's, the Huntsman's, the Emberdactyl's and the Lord of the
 * Flock's), so the game draws it like any block instead of posing and drawing the whole model every frame (December 26,
 * 2026: twenty Rat King trophies lagged a player's game). The file's layout is in the tool's docstring.
 */
public final class TrophyMesh
{
    /** "DTM2". */
    public static final int MAGIC = 0x44544D32;

    /** Cut out, lit: the figure itself. */
    public static final int KIND_BASE = 0;
    /** See-through, lit (the Huntsman's ice, the Lord of the Flock's overlay and clear parts). */
    public static final int KIND_LIT = 1;
    /** See-through, full bright (every glow, at its design's strength). */
    public static final int KIND_GLOW = 2;
    /** The Colossus's lava streams in their cool colour: cut out, full bright, always there. */
    public static final int KIND_STREAMS = 3;
    /** The Colossus's streams in their hot colour, for the moving bands (their texels' alphas say how far down). */
    public static final int KIND_HOT = 4;
    /** The Colossus's streams in their cool colour, for the moving bands. */
    public static final int KIND_COOL = 5;

    /** The face's back is drawn too (GeckoLib drew both sides, and this side can be seen). */
    public static final int FLAG_BACK = 1;

    final int count;
    final byte[] kinds;
    final byte[] flags;
    /** count x 4 corners x (x, y, z), in the block, facing north. */
    final float[] corners;
    /** count x 4 corners x (u, v), 0 to 1 across the design's sheet. */
    final float[] uvs;
    /** count x (x, y, z). */
    final float[] normals;

    private TrophyMesh(int count)
    {
        this.count = count;
        this.kinds = new byte[count];
        this.flags = new byte[count];
        this.corners = new float[count * 12];
        this.uvs = new float[count * 8];
        this.normals = new float[count * 3];
    }

    static TrophyMesh read(InputStream stream) throws IOException
    {
        DataInputStream in = new DataInputStream(new BufferedInputStream(stream));
        if (in.readInt() != MAGIC)
        {
            throw new IOException("not a trophy mesh (or one from an older version of the tool)");
        }
        int count = in.readInt();
        if (count < 0 || count > 1_000_000)
        {
            throw new IOException("a trophy mesh with " + count + " faces");
        }
        float[] low = {in.readFloat(), in.readFloat(), in.readFloat()};
        float[] spread = {in.readFloat(), in.readFloat(), in.readFloat()};
        TrophyMesh mesh = new TrophyMesh(count);
        for (int i = 0; i < count; i++)
        {
            mesh.kinds[i] = in.readByte();
            mesh.flags[i] = in.readByte();
            for (int c = 0; c < 4; c++)
            {
                for (int k = 0; k < 3; k++)
                {
                    mesh.corners[i * 12 + c * 3 + k] = low[k] + spread[k] * in.readUnsignedShort() / 65535.0F;
                }
                mesh.uvs[i * 8 + c * 2] = in.readUnsignedShort() / 65535.0F;
                mesh.uvs[i * 8 + c * 2 + 1] = in.readUnsignedShort() / 65535.0F;
            }
            for (int k = 0; k < 3; k++)
            {
                mesh.normals[i * 3 + k] = in.readByte() / 127.0F;
            }
        }
        return mesh;
    }
}
