package io.github.javadevskills.sample;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class WordStatsTest {
    @Test
    void countsCaseInsensitivelyAndBreaksTiesAlphabetically() {
        var top = WordStats.topWords("Java java JVM, jit; JIT! Ankara", 3);
        assertEquals(List.of(new WordStats.Entry("java", 2), new WordStats.Entry("jit", 2), new WordStats.Entry("ankara", 1)), top);
    }

    @Test
    void emptyInputGivesEmptyResult() {
        assertEquals(List.of(), WordStats.topWords("  ,, ", 5));
    }
}
