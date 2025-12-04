# 🏰 LanLord

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-linux-lightgrey.svg)

**LanLord** is a powerful, modern, and user-friendly network investigation tool designed to give you complete visibility over your local network. 

With a beautiful terminal interface powered by `rich`, LanLord scans your network, identifies devices, resolves hostnames (including mDNS/Bonjour), and provides detailed vendor information—all without needing root privileges for every run.

---

## ✨ Features

- **🔍 Fast Network Scanning**: Rapidly discovers active devices using ARP scans.
- **🏷️ Smart Device Identification**:
  - **Vendor Lookup**: Uses an extensive database to identify device manufacturers.
  - **Hostname Resolution**: Resolves hostnames via DNS and mDNS (Bonjour) for Apple, Linux, and IoT devices.
- **🎨 Beautiful UI**: Clean, tabulated output with color-coded status indicators.
- **📊 Network Statistics**: View total devices, subnet capacity, and network utilization at a glance.
- **🚀 Non-Root Execution**: Includes a build system that capabilities to the binary, allowing it to run without `sudo`.
- **📦 Standalone Binary**: Easily package the tool into a single portable executable.

---

## 🚀 Installation

### Prerequisites

- Python 3.10 or higher
- `uv` (recommended) or `pip`
- Linux (requires `setcap` for non-root packet capture)

### Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/lanlord.git
    cd lanlord
    ```

2.  **Install dependencies:**
    ```bash
    uv sync
    # OR
    pip install -r requirements.txt
    ```

---

## 🛠️ Usage

### Running from Source

You can run the tool directly using Python. Note that raw socket access usually requires `sudo` unless configured otherwise.

```bash
sudo uv run python lanlord/main.py
```

### Building the Standalone Executable (Recommended)

LanLord includes a build script that packages the application and automatically applies the necessary capabilities so you can run it **without sudo**.

1.  **Run the build script:**
    ```bash
    ./build.py
    ```
    *Note: The script will ask for `sudo` permission once to apply `setcap` to the final binary.*

2.  **Run the executable:**
    ```bash
    ./dist/lanlord
    ```

---

## 🖥️ Output Example

```text
╭───────────────────────────────────────────── Network Information ──────────────────────────────────────────────╮
│      Interface: enp2s0              IP: 10.0.0.5             Gateway: 10.0.0.1         Subnet: 10.0.0.0/24     │
╰────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
                                         Discovered Devices                                          
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┓
┃ IP Address ┃ MAC Address       ┃ Vendor                       ┃ Hostname                   ┃ Ping ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━┩
│ 10.0.0.1   │ 98:25:4a:6f:ab:49 │ TP-Link Systems Inc          │ Unknown                    │  ✅  │
│ 10.0.0.3   │ 98:fa:9b:00:36:d1 │ Unknown                      │ tiny-9.local               │  ✅  │
│ 10.0.0.51  │ 6c:3a:ff:91:4a:2d │ Apple, Inc.                  │ Unknown                    │  ✅  │
│ 10.0.0.55  │ a2:53:f8:cd:23:e6 │ Unknown                      │ scottmba.local             │  ✅  │
└────────────┴───────────────────┴──────────────────────────────┴────────────────────────────┴──────┘
                                                                                                           
                              Total Devices Found: 40 / 254 (15.7% utilized)
```

---

## 🔧 Configuration

- **Update Vendor Database**:
  To ensure you have the latest MAC address vendor mappings, run:
  ```bash
  ./dist/lanlord --update-vendors
  ```

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1.  Fork the project
2.  Create your feature branch (`git checkout -b feature/AmazingFeature`)
3.  Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4.  Push to the branch (`git push origin feature/AmazingFeature`)
5.  Open a Pull Request

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
