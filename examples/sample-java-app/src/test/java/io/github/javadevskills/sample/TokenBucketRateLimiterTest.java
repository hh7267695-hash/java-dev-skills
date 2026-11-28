package io.github.javadevskills.sample;

import static org.junit.jupiter.api.Assertions.*;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class TokenBucketRateLimiterTest {

    static final class MutableClock extends Clock {
        private Instant now = Instant.parse("2025-01-01T00:00:00Z");
        void advance(Duration d) { now = now.plus(d); }
        @Override public ZoneId getZone() { return ZoneOffset.UTC; }
        @Override public Clock withZone(ZoneId zone) { return this; }
        @Override public Instant instant() { return now; }
    }

    @Test
    void allowsBurstUpToCapacityThenRejects() {
        var limiter = new TokenBucketRateLimiter(3, Duration.ofSeconds(1), new MutableClock());
        assertTrue(limiter.tryAcquire());
        assertTrue(limiter.tryAcquire());
        assertTrue(limiter.tryAcquire());
        assertFalse(limiter.tryAcquire());
    }

    @Test
    void refillsOverTimeButNeverAboveCapacity() {
        var clock = new MutableClock();
        var limiter = new TokenBucketRateLimiter(2, Duration.ofMillis(100), clock);
        limiter.tryAcquire(); limiter.tryAcquire();
        clock.advance(Duration.ofMillis(150));
        assertEquals(1, limiter.available());
        clock.advance(Duration.ofSeconds(10));
        assertEquals(2, limiter.available());
    }

    @Test
    void rejectsInvalidArguments() {
        assertThrows(IllegalArgumentException.class, () -> new TokenBucketRateLimiter(0, Duration.ofSeconds(1), Clock.systemUTC()));
        assertThrows(IllegalArgumentException.class, () -> new TokenBucketRateLimiter(1, Duration.ZERO, Clock.systemUTC()));
    }

    @Test
    void neverGrantsMoreThanCapacityUnderContention() throws Exception {
        var limiter = new TokenBucketRateLimiter(50, Duration.ofDays(1), new MutableClock());
        var granted = new AtomicInteger();
        List<Integer> ignored = new ParallelFetcher(64).fetchAll(IntStream.range(0, 1_000).boxed().toList(),
            i -> { if (limiter.tryAcquire()) granted.incrementAndGet(); return i; });
        assertEquals(1_000, ignored.size());
        assertEquals(50, granted.get());
    }
}
