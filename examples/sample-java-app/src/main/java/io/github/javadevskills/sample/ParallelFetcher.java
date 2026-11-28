package io.github.javadevskills.sample;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.Semaphore;
import java.util.function.Function;

/**
 * Runs blocking calls concurrently on virtual threads while bounding concurrency
 * to a scarce resource with a {@link Semaphore} (virtual threads are never pooled).
 */
public final class ParallelFetcher {
    private final Semaphore permits;

    public ParallelFetcher(int maxConcurrency) {
        if (maxConcurrency <= 0) throw new IllegalArgumentException("maxConcurrency must be > 0");
        this.permits = new Semaphore(maxConcurrency);
    }

    /** Applies {@code call} to every input concurrently, preserving input order in the result. */
    public <I, O> List<O> fetchAll(List<I> inputs, Function<I, O> call) throws InterruptedException {
        try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
            List<Future<O>> futures = new ArrayList<>(inputs.size());
            for (I input : inputs) {
                futures.add(executor.submit(() -> {
                    permits.acquire();
                    try {
                        return call.apply(input);
                    } finally {
                        permits.release();
                    }
                }));
            }
            List<O> out = new ArrayList<>(futures.size());
            for (Future<O> f : futures) {
                try {
                    out.add(f.get());
                } catch (ExecutionException e) {
                    throw new IllegalStateException("task failed", e.getCause());
                }
            }
            return List.copyOf(out);
        }
    }
}
