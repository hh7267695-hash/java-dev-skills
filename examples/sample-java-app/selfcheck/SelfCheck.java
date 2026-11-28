import io.github.javadevskills.sample.*;
import java.time.*;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.stream.IntStream;

/** Dependency-free verification harness (runs without JUnit / network). */
public final class SelfCheck {
    static int passed, failed;
    static void check(String name, boolean ok) { if (ok) passed++; else failed++; System.out.println((ok ? "PASS " : "FAIL ") + name); }

    public static void main(String[] args) throws Exception {
        Clock fixed = Clock.fixed(Instant.parse("2025-01-01T00:00:00Z"), ZoneOffset.UTC);
        var l = new TokenBucketRateLimiter(3, Duration.ofSeconds(1), fixed);
        check("burst allowed", l.tryAcquire() && l.tryAcquire() && l.tryAcquire());
        check("fourth rejected", !l.tryAcquire());

        var contended = new TokenBucketRateLimiter(50, Duration.ofDays(1), fixed);
        var granted = new AtomicInteger();
        List<Integer> res = new ParallelFetcher(64).fetchAll(IntStream.range(0, 1000).boxed().toList(),
            i -> { if (contended.tryAcquire()) granted.incrementAndGet(); return i * 2; });
        check("virtual-thread results ordered", res.get(999) == 1998 && res.size() == 1000);
        check("limiter exact under contention (50)", granted.get() == 50);

        var top = WordStats.topWords("Java java JVM jit JIT", 2);
        check("word stats", top.equals(List.of(new WordStats.Entry("java", 2), new WordStats.Entry("jit", 2))));
        try { new TokenBucketRateLimiter(0, Duration.ofSeconds(1), fixed); check("invalid capacity rejected", false); }
        catch (IllegalArgumentException e) { check("invalid capacity rejected", true); }

        System.out.println("passed=" + passed + " failed=" + failed);
        if (failed > 0) System.exit(1);
    }
}
