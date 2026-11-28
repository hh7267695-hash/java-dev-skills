# Example Prompts

Reference plans from `tests/routing-eval/cases.json`. They define what good routing looks like; `scripts/eval_routing.py` measures whether a real agent session matches them. The language of the request must not change the plan.

| Language | Prompt | Tier | Expected team |
|---|---|---|---|
| en | Explain what a sealed interface is in Java and when to use it. | simple | main session only — skills: java-core-language |
| tr | Java'da sealed interface nedir, ne zaman kullanılır? Kısaca açıkla. | simple | main session only — skills: java-core-language |
| de | Warum verliert meine HashMap Einträge, nachdem ich ein Feld des Schlüsselobjekts geändert habe? | simple | main session only — skills: generics-collections |
| es | Arregla el NullPointerException que aparece en OrderService.java línea 88. | simple | main session only — skills: debugging-diagnostics |
| en | Write JUnit tests with Mockito for PaymentService, covering declined payments. | standard | testing-engineer — skills: junit-testing, mockito-mocking |
| de | Schreibe Unit-Tests mit JUnit und Mockito für die Klasse PaymentService. | standard | testing-engineer — skills: junit-testing, mockito-mocking |
| fr | Notre service Spring Boot a une latence p99 élevée et de longues pauses GC. Analyse avec JFR et propose un réglage de G1. | standard | performance-engineer — skills: profiling-benchmarking, garbage-collection-tuning |
| ja | このプルリクエストの並行処理のバグをレビューしてください。 | standard | code-reviewer — skills: code-review, concurrency-multithreading |
| tr | Paper sunucumda TPS düşük ve MSPT çok yüksek. spark ile hangi pluginin lag yaptığını bul. | standard | performance-engineer — skills: minecraft-performance, paper-bukkit-plugins |
| es | Crea un plugin de Paper con un comando /hola y un listener de entrada de jugadores. | standard | minecraft-plugin-developer — skills: paper-bukkit-plugins, minecraft-java-fundamentals |
| en | Create a Fabric mod that injects a mixin into MinecraftServer and syncs a mana value to the client with a custom payload. | standard | minecraft-mod-developer — skills: fabric-mod-development, mixin-development, minecraft-networking |
| pt | Meu mod Fabric funciona no singleplayer mas crasha no servidor dedicado com NoClassDefFoundError net/minecraft/client. | simple | main session only — skills: minecraft-client-server |
| ru | Проверь контроллер логина на SQL-инъекции и правильное хеширование паролей. | standard | security-engineer — skills: java-security |
| zh | 用虚拟线程和信号量实现一个限制并发的 HTTP 抓取器。 | standard | main session only — skills: virtual-threads-structured-concurrency, networking-websocket |
| en | Add a code formatting plugin to our Gradle build. | simple | main session only — skills: gradle-build |
| tr | Gradle projem için GitHub Actions ile derleme ve test pipeline'ı kur. | standard | main session only — skills: ci-cd-pipelines, gradle-build |
| en | Build a production-ready Spring Boot REST API from scratch with PostgreSQL, JPA, authentication and Testcontainers integration tests. | complex | java-architect, java-developer, testing-engineer, security-engineer, code-reviewer — skills: spring-boot-rest-api, jpa-hibernate, database-jdbc-sql, java-security, integration-testing |
| fr | Migrer tout notre projet Maven multi-module de Java 17 vers Java 25 et Spring Boot 4, y compris la CI et les tests. | complex | java-architect, java-developer, testing-engineer, code-reviewer — skills: modern-java-features, maven-build, spring-boot-rest-api, ci-cd-pipelines |
| de | Welche Fabric-API-Version passt zu Minecraft 26.3? | simple | main session only — skills: fabric-mod-development |
| ja | 本番環境でヒープが増え続けて OutOfMemoryError になります。原因の調べ方を教えてください。 | simple | main session only — skills: memory-management-leaks |
