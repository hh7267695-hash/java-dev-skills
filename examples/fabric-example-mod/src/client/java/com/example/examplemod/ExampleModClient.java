package com.example.examplemod;

import net.fabricmc.api.ClientModInitializer;

/** Client-only entrypoint: rendering, key bindings and screens belong in this source set. */
public final class ExampleModClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        ExampleMod.LOGGER.info("[{}] client initialized", ExampleMod.MOD_ID);
    }
}
