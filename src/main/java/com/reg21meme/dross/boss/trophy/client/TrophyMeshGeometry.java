package com.reg21meme.dross.boss.trophy.client;

import com.mojang.math.Transformation;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.Material;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.client.resources.model.ModelState;
import net.minecraft.core.Direction;
import net.neoforged.neoforge.client.model.IQuadTransformer;
import net.neoforged.neoforge.client.model.geometry.IGeometryBakingContext;
import net.neoforged.neoforge.client.model.geometry.IUnbakedGeometry;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

/**
 * A trophy design's baked faces ({@link TrophyMesh}) made into the quads of a {@link TrophyBakedModel}, turned to the
 * blockstate's facing (its {@code "y"}, about the block's middle). Built once each time the game loads its models; the
 * game then builds them into the land's meshes with the blocks around them.
 */
public final class TrophyMeshGeometry implements IUnbakedGeometry<TrophyMeshGeometry>
{
    private static final int STRIDE = IQuadTransformer.STRIDE;
    /** Opaque white: the texels' own colours. */
    private static final int WHITE = 0xFFFFFFFF;

    private final TrophyMesh mesh;

    TrophyMeshGeometry(TrophyMesh mesh)
    {
        this.mesh = mesh;
    }

    @Override
    public BakedModel bake(IGeometryBakingContext context, ModelBaker baker, Function<Material, TextureAtlasSprite> spriteGetter,
                           ModelState modelState, ItemOverrides overrides)
    {
        TextureAtlasSprite sheet = spriteGetter.apply(context.getMaterial("sheet"));
        TextureAtlasSprite particle = spriteGetter.apply(context.getMaterial("particle"));

        // The blockstate's turn, about the block's middle.
        Transformation rotation = modelState.getRotation();
        Matrix4f turn = new Matrix4f();
        Matrix3f normalTurn = new Matrix3f();
        if (!rotation.isIdentity())
        {
            turn.translate(0.5F, 0.5F, 0.5F).mul(rotation.getMatrix()).translate(-0.5F, -0.5F, -0.5F);
            normalTurn.set(rotation.getNormalMatrix());
        }

        List<BakedQuad> cutout = new ArrayList<>();
        List<BakedQuad> translucent = new ArrayList<>();
        List<BakedQuad> hot = new ArrayList<>();
        List<BakedQuad> cool = new ArrayList<>();
        Vector3f[] corners = {new Vector3f(), new Vector3f(), new Vector3f(), new Vector3f()};
        float[] us = new float[4];
        float[] vs = new float[4];
        Vector3f normal = new Vector3f();
        TrophyMesh m = this.mesh;
        for (int i = 0; i < m.count; i++)
        {
            for (int c = 0; c < 4; c++)
            {
                int p = i * 12 + c * 3;
                turn.transformPosition(m.corners[p], m.corners[p + 1], m.corners[p + 2], corners[c]);
                us[c] = sheet.getU(m.uvs[i * 8 + c * 2]);
                vs[c] = sheet.getV(m.uvs[i * 8 + c * 2 + 1]);
            }
            normal.set(m.normals[i * 3], m.normals[i * 3 + 1], m.normals[i * 3 + 2]).mul(normalTurn).normalize();
            int kind = m.kinds[i];
            boolean bright = kind != TrophyMesh.KIND_BASE && kind != TrophyMesh.KIND_LIT;
            List<BakedQuad> into = switch (kind)
            {
                case TrophyMesh.KIND_BASE, TrophyMesh.KIND_STREAMS -> cutout;
                case TrophyMesh.KIND_LIT, TrophyMesh.KIND_GLOW -> translucent;
                case TrophyMesh.KIND_HOT -> hot;
                case TrophyMesh.KIND_COOL -> cool;
                default -> null;
            };
            if (into == null)
            {
                continue;
            }
            into.add(quad(corners, us, vs, normal, false, bright, sheet));
            if ((m.flags[i] & TrophyMesh.FLAG_BACK) != 0)
            {
                into.add(quad(corners, us, vs, normal, true, bright, sheet));
            }
        }
        return new TrophyBakedModel(cutout, translucent, hot, cool, particle, context.getTransforms(), overrides,
                context.useBlockLight());
    }

    /**
     * One face (its back: the corners the other way round, facing the other way). A bright face is full bright (the
     * light baked into it: NeoForge takes the brighter of it and the block's) and unshaded.
     */
    private static BakedQuad quad(Vector3f[] corners, float[] us, float[] vs, Vector3f normal, boolean back, boolean bright,
                                  TextureAtlasSprite sprite)
    {
        int[] data = new int[4 * STRIDE];
        float nx = back ? -normal.x : normal.x;
        float ny = back ? -normal.y : normal.y;
        float nz = back ? -normal.z : normal.z;
        int packedNormal = (((byte) Math.round(nx * 127.0F)) & 0xFF)
                | ((((byte) Math.round(ny * 127.0F)) & 0xFF) << 8)
                | ((((byte) Math.round(nz * 127.0F)) & 0xFF) << 16);
        for (int v = 0; v < 4; v++)
        {
            int c = back ? 3 - v : v;
            int o = v * STRIDE;
            data[o + IQuadTransformer.POSITION] = Float.floatToRawIntBits(corners[c].x);
            data[o + IQuadTransformer.POSITION + 1] = Float.floatToRawIntBits(corners[c].y);
            data[o + IQuadTransformer.POSITION + 2] = Float.floatToRawIntBits(corners[c].z);
            data[o + IQuadTransformer.COLOR] = WHITE;
            data[o + IQuadTransformer.UV0] = Float.floatToRawIntBits(us[c]);
            data[o + IQuadTransformer.UV0 + 1] = Float.floatToRawIntBits(vs[c]);
            data[o + IQuadTransformer.UV2] = bright ? LightTexture.FULL_BRIGHT : 0;
            data[o + IQuadTransformer.NORMAL] = packedNormal;
        }
        return new BakedQuad(data, -1, Direction.getNearest(nx, ny, nz), sprite, !bright, false);
    }
}
