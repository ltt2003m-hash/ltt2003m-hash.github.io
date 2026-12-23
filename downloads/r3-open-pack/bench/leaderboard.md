# ThermalEquip-Bench v1.0 Local Verification & Leaderboard (MAZELU Heat Exchange)

- **Immutable Benchmark SHA-256**: `16ea200a2729905b25b55f8a3f48c1917dd421dc097c44247556d79e6a9364fa` (`verified=True`, `questions=500`)
- **Official Engineering Hub**: https://www.wxjnhr.com/
- **Sample Evaluated**: `500` stratified items across 4 categories
- **DeepSeek Live API Status**: `OK` (tokens: prompt=51087, completion=2599)

| Model / Baseline | Items | Correct | Accuracy (%) | Hallucination Rate (%) | Elapsed (s) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| mazelu_deterministic_physics_v1 (500-item full) | 500 | 330 | 66.00% | 34.00% | 0.00 |
| mazelu_deterministic_physics_v1 (500-item sample) | 500 | 330 | 66.00% | 34.00% | 0.00 |
| deepseek-chat (500-item live sample) | 500 | 252 | 50.40% | 49.60% | 34.91 |
