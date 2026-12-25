# Stage 2: Estimation

Round hard. The purpose is to find the right order of magnitude and the first bottleneck. Show the inputs and arithmetic for every figure.

## Five steps

**1. Request rate**

```
average per second = daily active users x actions per user per day / 86,400
peak per second    = average x peak factor
```

Choose the peak factor from the shape of the traffic and say which one you used:

| Traffic shape | Starting point |
|---|---|
| Global, spread over the day | 2-3x |
| One region, evening or office-hours peak | 5-10x |
| Flash event: ticket sale, exam opening, push notification | Do not use a factor. Compute it: people arriving x actions each / seconds they arrive in |

Calculate reads and writes separately. Their peaks may come at different times.

**Not every load starts from daily users.** Work from whatever the requirement gives: bookings x views per booking, devices x reports per minute, open dashboards / refresh interval.

**Work that falls due all at once** (reminders on the hour, month-end reports, nightly jobs):

```
time to clear = items due x seconds per call / parallel calls
```

A slow external call makes this the real bottleneck in many low-traffic systems.

**Known busy days.** If the user gives a busy-day multiplier, multiply it by the peak within that day: a 5x month-end with a 5x busiest hour is 25x the average second.

**Load your own design adds.** Polling, waiting-room checks, retries and health checks are requests too. 100,000 people polling every 5 seconds make 20,000 requests per second. Estimate this again after Stage 5.

**2. Data volume**

```
raw   = rows per day x bytes per row x retention days
total = raw x index overhead (start with 1.5-2x) x number of copies
```

Keep blobs (images, video, documents) apart from rows. They go to different storage.

**3. Latency budget**

If there is a known end-to-end figure, split the target across network, gateway, application, cache, database and external calls, and leave a buffer. If an external call alone uses most of the budget, it probably belongs off the synchronous path. Percentiles do not add up exactly, so treat the split as a budget and not a prediction.

**4. Cross-check, then name the first bottleneck** using the first table below. Compare the estimates with any known total. If your assumed uploads would fill 500 GB a year and the database holds 40 GB after three years, the assumption is wrong.

**5. Only then choose how to scale** using the second table.

## System shape to first bottleneck

The same 10k requests per second hurts in different places:

| System shape | Look here first |
|---|---|
| Read-heavy: redirects, content pages | Cache hit rate, hot keys, bandwidth |
| Competition for limited stock: booking, tickets, ride matching | Row locks, transaction length, overselling |
| Order-sensitive: trading, chat | Ordering within one key, fan-out, hot partitions |
| Long tasks: transcoding, LLM inference | Worker capacity, queue lag, retries, timeouts |
| High-frequency signals: location, telemetry | Write throughput, geospatial query cost |
| Large-scale aggregation | Full scans, analytics competing with transactions |

The bottleneck is not always throughput. In a low-traffic system it may be correctness under concurrency, an unreliable external dependency or operational effort. Say so when that is the case.

## Symptom to first move

| Symptom | Think of first | Do not jump to |
|---|---|---|
| Popular reads dominate | Index, cache, read replica, materialized view | Sharding |
| One row or key is contested | Conditional update, lock, queue per key | More application servers |
| Write spikes that can wait | Queue, batching, backpressure | Synchronous writes to every downstream |
| Data size slows operations | Partitioning, archiving | Many shards from day one |
| High cross-region latency | Regional cache, read replica, async replication | Strong cross-region consistency everywhere |

## No numbers at all

Pick a scale, label it **Assumed**, and continue:

| Scale | Starting architecture |
|---|---|
| Internal tool, thousands of daily users | One relational database with a standby. Usually nothing else |
| Consumer product, up to tens of millions | Add caching and read replicas where the read path needs them |
| Platform, hundreds of millions | Partitioning or sharding becomes a real question |

## Rough limits

Starting points for one well-tuned node, not guarantees. Label them **Assumed** and replace them with the user's benchmarks when available.

| Component | Order of magnitude |
|---|---|
| Relational database, simple indexed reads | Thousands to tens of thousands per second |
| Relational database, small write transactions | Thousands per second |
| Relational database storing files or images in rows | Limited by bytes, not queries. Backups, cache and any `SELECT *` suffer first |
| One application server doing simple requests | Hundreds to thousands per second, usually capped by its connection pool or slow downstream calls |
| Database connections | Often a few hundred before a pooler is needed |
| Updates to one contested row | 1 / time the lock is held. At 5 ms, about 200 per second |
| In-memory cache, simple operations | Around 100k per second |

The contested-row line matters most: adding servers does not raise it.

## Sizing a waiting room

When far more people arrive than can succeed, admit them at the rate the system can sell:

```
admissions per second = orders per second you can complete / share of admitted people who buy
people shopping at once = admissions per second x average seconds spent shopping
```

Then check that the people shopping at once fit within the stock still available and the connection limits.
