package io.github.javadevskills.sample;

import java.time.Clock;
import java.time.Duration;
import java.util.Objects;
import java.util.concurrent.locks.ReentrantLock;

/**
 * Thread-safe token-bucket rate limiter.
 *
 * <p>Uses a {@link ReentrantLock} rather than {@code synchronized} so callers running on
 * virtual threads never pin their carrier on JDK 21-23. Time comes from an injected
 * {@link Clock} so behavior is deterministic in tests.
 */
public final class TokenBucketRateLimiter {
    private final long capacity;
    private final long refillNanosPerToken;
    private final Clock clock;
    private final ReentrantLock lock = new ReentrantLock();

    // guarded by lock
    private long tokens;
    private long lastRefillNanos;

    /**
     * @param capacity maximum burst size, {@code > 0}
     * @param refillPeriod time to regain one token, positive
     * @param clock time source
     */
    public TokenBucketRateLimiter(long capacity, Duration refillPeriod, Clock clock) {
        if (capacity <= 0) throw new IllegalArgumentException("capacity must be > 0");
        Objects.requireNonNull(refillPeriod, "refillPeriod");
        if (refillPeriod.isZero() || refillPeriod.isNegative()) throw new IllegalArgumentException("refillPeriod must be positive");
        this.capacity = capacity;
        this.refillNanosPerToken = refillPeriod.toNanos();
        this.clock = Objects.requireNonNull(clock, "clock");
        this.tokens = capacity;
        this.lastRefillNanos = nanos();
    }

    /** Attempts to take one token; never blocks. */
    public boolean tryAcquire() {
        lock.lock();
        try {
            refill();
            if (tokens == 0) return false;
            tokens--;
            return true;
        } finally {
            lock.unlock();
        }
    }

    /** Currently available tokens (after refill). */
    public long available() {
        lock.lock();
        try {
            refill();
            return tokens;
        } finally {
            lock.unlock();
        }
    }

    private void refill() {
        long now = nanos();
        long elapsed = now - lastRefillNanos;
        if (elapsed < refillNanosPerToken) return;
        long newTokens = elapsed / refillNanosPerToken;
        tokens = Math.min(capacity, tokens + newTokens);
        lastRefillNanos += newTokens * refillNanosPerToken;
        if (tokens == capacity) lastRefillNanos = now;
    }

    private long nanos() {
        var i = clock.instant();
        return Math.addExact(Math.multiplyExact(i.getEpochSecond(), 1_000_000_000L), i.getNano());
    }
}
