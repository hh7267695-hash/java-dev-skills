package io.github.javadevskills.sample;

import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.function.Function;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

/** Stream API example: top-N word frequencies, locale-independent. */
public final class WordStats {
    private static final Pattern NON_WORD = Pattern.compile("[^\\p{L}\\p{N}]+");

    private WordStats() {}

    public record Entry(String word, long count) {}

    public static List<Entry> topWords(String text, int n) {
        if (n < 0) throw new IllegalArgumentException("n must be >= 0");
        Map<String, Long> counts = NON_WORD.splitAsStream(text.toLowerCase(Locale.ROOT))
            .filter(w -> !w.isEmpty())
            .collect(Collectors.groupingBy(Function.identity(), Collectors.counting()));
        return counts.entrySet().stream()
            .sorted(Map.Entry.<String, Long>comparingByValue(Comparator.reverseOrder()).thenComparing(Map.Entry.comparingByKey()))
            .limit(n)
            .map(e -> new Entry(e.getKey(), e.getValue()))
            .toList();
    }
}
