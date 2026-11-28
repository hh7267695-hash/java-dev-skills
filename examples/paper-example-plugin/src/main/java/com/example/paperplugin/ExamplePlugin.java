package com.example.paperplugin;

import com.mojang.brigadier.Command;
import io.papermc.paper.command.brigadier.Commands;
import io.papermc.paper.plugin.lifecycle.event.types.LifecycleEvents;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import org.bukkit.NamespacedKey;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;

/** Command via Paper's Brigadier lifecycle API, join listener, and per-player data in a PDC. */
public final class ExamplePlugin extends JavaPlugin implements Listener {
    private NamespacedKey joinsKey;

    @Override
    public void onEnable() {
        joinsKey = new NamespacedKey(this, "joins");
        getServer().getPluginManager().registerEvents(this, this);
        getLifecycleManager().registerEventHandler(LifecycleEvents.COMMANDS, event ->
            event.registrar().register(
                Commands.literal("hello")
                    .requires(source -> source.getSender().hasPermission("example.hello"))
                    .executes(ctx -> {
                        ctx.getSource().getSender().sendMessage(Component.text("Hello from Java Dev Skills!", NamedTextColor.GREEN));
                        return Command.SINGLE_SUCCESS;
                    })
                    .build(),
                "Greets the sender"));
        getSLF4JLogger().info("Enabled");
    }

    @EventHandler(priority = EventPriority.MONITOR)
    public void onJoin(PlayerJoinEvent event) {
        var pdc = event.getPlayer().getPersistentDataContainer();
        int joins = pdc.getOrDefault(joinsKey, PersistentDataType.INTEGER, 0) + 1;
        pdc.set(joinsKey, PersistentDataType.INTEGER, joins);
        event.getPlayer().sendMessage(Component.text("Welcome! Join #" + joins, NamedTextColor.AQUA));
    }
}
