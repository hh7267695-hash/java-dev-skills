package com.example.examplemod;

import java.util.concurrent.atomic.AtomicLong;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Common (both sides) entrypoint. Must not reference net.minecraft.client classes. */
public final class ExampleMod implements ModInitializer {
    public static final String MOD_ID = "examplemod";
    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

    private static final AtomicLong TICKS = new AtomicLong();

    @Override
    public void onInitialize() {
        ServerLifecycleEvents.SERVER_STARTED.register(server -> LOGGER.info("[{}] server started", MOD_ID));
        // Cheap per-tick work only: the whole tick budget is 50 ms.
        ServerTickEvents.END_SERVER_TICK.register(server -> {
            if (TICKS.incrementAndGet() % 6000 == 0) LOGGER.debug("[{}] {} ticks elapsed", MOD_ID, TICKS.get());
        });
        LOGGER.info("[{}] initialized", MOD_ID);
    }
}
