k# Ubuntu Lab APT Cache Experiment

## Motivation

In the computer lab, 15 machines often run `apt update` and `apt upgrade` simultaneously, which
causes redundant downloads and takes a lot of time. The goal of this experiment was to test if
implementing local package caching with `apt-cacher-ng` would improve the process.  
“Improve” means to shorten the time the update takes, as well as to move the network load from 
the school-wide network to the lab network. 

## Experiment Design

The experiment was split into two parts, **Before** and **After**. 

- **Before**: all PCs were downloading directly from official Ubuntu repositories.  
- **After**: a 16th PC was set up with `apt-cacher-ng`, which the 15 tested PCs had set up as a proxy in 
`/etc/apt/apt.conf.d/00proxy`. All computers were running in a ramfs overlayroot, and the two parts 
were separated by a reboot to ensure a clean slate.  

The [measured metrics](data/data.jsonl) were:

- Update duration  
- Upgrade duration  
- Bytes transferred  

From the measured metrics, the following were calculated:

- Throughput  
- Slowest client time  
- Average update time  
- Average upgrade time  

## Test Environment

### Hardware

- Each tested computer: Intel i7-4770, 16GB total memory (8GB usable, 8GB for ramfs)  
- 8GB ramfs as overlayroot  
- 1G Ethernet NIC  
- Caching server identical to tested PCs  
- All PCs directly connected to the same switch (1G)  
- External internet bandwidth: 1G  

### Network Architecture

- All clients used IPv4 behind one common NAT  
- Cache server directly connected to the same switch as clients  

## Data Collection Method

Test runs were executed with a [script](scripts/client-script.sh) served by a [web server](main.go) running on the caching server, 
and data was sent to an HTTP API on the same server. Data was logged into a [.jsonl file](data/data.jsonl).  

Collected fields:

- `client_id`  
- `duration_s`  
- `end_time`  
- `experiment_id` (before/after)  
- `operation` (update/upgrade)  
- `received_at`  
- `rx_bytes` (from `/sys/class/net/eno1/statistics/rx_bytes`)  
- `tx_bytes` (from `/sys/class/net/eno1/statistics/tx_bytes`)  

**Notes:**  
- PC3 and PC12 ran into unrelated apt issues and were removed from the dataset  
- Planned data collection for `apt install` was not performed due to issues and time constraints  

## Results

The data was turned into graphs with the [script](data/graph.py).

![Update Median Duration](data/update_median_duration.png)  
![Update Median Throughput](data/update_median_throughput.png)  
![Update PC Comparison](data/update_pc_comparison.png)  
![Update Slowest PC](data/update_slowest_pc.png)  
![Upgrade Median Duration](data/upgrade_median_duration.png)  
![Upgrade Median Throughput](data/upgrade_median_throughput.png)  
![Upgrade PC Comparison](data/upgrade_pc_comparison.png)  
![Upgrade Slowest PC](data/upgrade_slowest_pc.png)  

Noticeable improvements were observed across the board. While `apt update` runs weren't very clear 
due to their smaller size, `apt upgrade` runs showed consistent improvements in both time and 
throughput of around **20–30%**.  

## Interpretation

The main cause for the improvements is likely the shorter path between clients and the proxy.  
Unlike remote repositories, data from the proxy doesn't traverse firewalls, routers, and other 
network equipment that slows down transfers.  

Notably, the slowest PC upgrade went from **~210s to ~140s**, saving ~70 seconds.  
Because `cluster-ssh` means waiting for the last PC to finish, this is a major improvement.  
Moving traffic to the lab network also prevents congestion for other classrooms.  

## Limitations

- 15-minute gap between before and after runs could introduce small network variations  
- No full control over package sizes; total downloaded data may differ  
- Tests were run only once, in a single lab environment  

## Conclusion

Caching packages reduced update times by about **20–30%**. Combined with reduced school network 
congestion, deploying `apt-cacher-ng` in a lab environment is highly beneficial.  
