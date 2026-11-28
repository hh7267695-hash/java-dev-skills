package com.example.examplemod.mixin;

import com.example.examplemod.ExampleMod;
import net.minecraft.server.MinecraftServer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Same target as the official Fabric example mod; logic delegated, member prefixed with the mod id. */
@Mixin(MinecraftServer.class)
public abstract class MinecraftServerMixin {
    @Inject(method = "loadLevel", at = @At("HEAD"))
    private void examplemod$onLoadLevel(CallbackInfo ci) {
        ExampleMod.LOGGER.info("[{}] loading level", ExampleMod.MOD_ID);
    }
}
