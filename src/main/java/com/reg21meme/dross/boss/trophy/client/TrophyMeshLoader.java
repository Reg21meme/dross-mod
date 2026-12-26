package com.reg21meme.dross.boss.trophy.client;

import com.google.gson.JsonDeserializationContext;
import com.google.gson.JsonObject;
import com.google.gson.JsonParseException;
import com.reg21meme.dross.Dross;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.GsonHelper;
import net.neoforged.neoforge.client.model.geometry.IGeometryLoader;

import java.io.IOException;
import java.io.InputStream;

/**
 * The {@code "loader": "dross:trophy_mesh"} of the trophies' block models ({@code models/block/trophy/<trophy>/design_<n>.json},
 * written by {@code tools/trophies/bake.py}): reads the design's baked faces from its {@code "mesh"} file. Its
 * textures: {@code "sheet"} (the design's packed texture, in the block atlas) and {@code "particle"}.
 */
public final class TrophyMeshLoader implements IGeometryLoader<TrophyMeshGeometry>
{
    public static final ResourceLocation ID = ResourceLocation.fromNamespaceAndPath(Dross.MODID, "trophy_mesh");
    public static final TrophyMeshLoader INSTANCE = new TrophyMeshLoader();

    private TrophyMeshLoader()
    {
    }

    @Override
    public TrophyMeshGeometry read(JsonObject json, JsonDeserializationContext context) throws JsonParseException
    {
        ResourceLocation location = ResourceLocation.parse(GsonHelper.getAsString(json, "mesh"));
        try (InputStream in = Minecraft.getInstance().getResourceManager().open(location))
        {
            return new TrophyMeshGeometry(TrophyMesh.read(in));
        }
        catch (IOException e)
        {
            throw new JsonParseException("Couldn't read the trophy mesh " + location + ": " + e.getMessage(), e);
        }
    }
}
