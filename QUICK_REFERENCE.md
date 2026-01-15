# CoronavirOSINT Quick Reference

## Installation (One-Time Setup)

```bash
git clone https://github.com/YOUR-USERNAME/CoronavirOSINT.git
cd CoronavirOSINT
./setup.sh
```

## Running the Tool

```bash
python3 CoronavirOSINT.py
```

## Main Menu Options

| Option | Feature | Use Case |
|--------|---------|----------|
| **1** | Live Global Dashboard | Real-time monitoring (auto-refresh every 30s) |
| **2** | Country Comparison | Compare specific countries or top 10 |
| **3** | Location Search | Search by country/region/city |
| **4** | Historical Trends | View accumulated data trends |
| **5** | Top Affected | Automatic top 10 ranking |
| **6** | Province Breakdown | Sub-national analysis |
| **7** | Export Data | Save to timestamped JSON |
| **8** | Exit | Quit (auto-saves data) |

## Quick Commands

### Live Monitoring
```
1 → Ctrl+C when done
```
Monitors 24/7 if needed, saves every 5 refreshes

### Country Comparison
```
2 → Press Enter (top 10)
or
2 → USA,CHN,ITA,ESP
```

### Search Specific Location
```
3 → USA → California → Los Angeles
```

### View Trends
```
4 → See all historical data
```

## Data Files

| File | Purpose |
|------|---------|
| `coronavirosint_data.json` | Persistent storage (auto-managed) |
| `covid19_export_*.json` | Manual exports (option 7) |

## Storage Quick Facts

- 1 hour = 16.5 KB
- 1 day = 397 KB
- 2 days = 793 KB
- 1 week = 2.7 MB
- 1 month = 11.6 MB

## Common ISO Country Codes

| Code | Country |
|------|---------|
| USA | United States |
| CHN | China |
| GBR | United Kingdom |
| ITA | Italy |
| ESP | Spain |
| FRA | France |
| DEU | Germany |
| CAN | Canada |
| AUS | Australia |
| IND | India |
| BRA | Brazil |
| RUS | Russia |
| JPN | Japan |
| KOR | South Korea |

## Keyboard Shortcuts

- **Ctrl+C** in live dashboard → Return to menu (saves data)
- **Ctrl+C** in menu → Exit program (saves data)

## Data Management

```bash
# Backup data
cp coronavirosint_data.json backup.json

# View data
cat coronavirosint_data.json

# Start fresh
rm coronavirosint_data.json

# Encrypt data
gpg --symmetric coronavirosint_data.json
```

## OPSEC Commands

```bash
# Run with ProxyChains
proxychains python3 CoronavirOSINT.py

# Run with Tor
proxychains4 python3 CoronavirOSINT.py

# Check network
curl -I https://covid-19-statistics.p.rapidapi.com
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| API Error | Check internet, verify API key, check rate limits |
| Import Error | `pip install requests --break-system-packages` |
| Permission Denied | `chmod +x CoronavirOSINT.py` |
| Colors Not Showing | Use modern terminal (Alacritty, iTerm2, etc.) |
| Data Not Saving | Check write permissions in directory |

## Update Tool

```bash
cd CoronavirOSINT
git pull origin main
pip install -r requirements.txt --upgrade
```

## Color Legend

- 🟡 **Yellow** = Confirmed cases
- 🔴 **Red** = Deaths
- 🟢 **Green** = Recovered
- 🔵 **Blue** = Active cases
- 🟦 **Cyan** = Information/headers

## Statistics Explained

| Stat | Formula |
|------|---------|
| Mortality Rate | (Deaths / Confirmed) × 100 |
| Recovery Rate | (Recovered / Confirmed) × 100 |
| Active Cases | Confirmed - Deaths - Recovered |

## Best Practices

✅ **DO:**
- Backup data regularly
- Verify critical info from official sources
- Use ProxyChains for sensitive investigations
- Export data before major updates
- Check API rate limits

❌ **DON'T:**
- Commit data files to git
- Share API keys publicly
- Run without backups for critical cases
- Trust data without verification
- Exceed API rate limits

## Investigation Workflows

### Daily Briefing (15 min)
```
1. Run tool
2. Option 1 (Live Dashboard)
3. Let run for 15 minutes
4. Exit (auto-saves)
```

### Country Analysis
```
1. Option 2 (Comparison)
2. Enter country codes
3. Note statistics
4. Option 7 (Export)
```

### Long-term Monitoring
```
1. Option 1 (Live Dashboard)
2. Leave running (hours/days)
3. Ctrl+C periodically to check
4. Option 4 to view trends
```

## API Information

- **Provider:** RapidAPI
- **Endpoint:** covid-19-statistics.p.rapidapi.com
- **Rate Limit:** Varies by tier
- **Key Location:** Inside CoronavirOSINT.py (line 185)

## Support & Resources

- **Documentation:** README.md
- **Security:** SECURITY.md
- **Contributing:** CONTRIBUTING.md
- **Issues:** GitHub Issues
- **Changelog:** CHANGELOG.md

## Version Check

```bash
head -n 20 CoronavirOSINT.py | grep "version"
```

## Quick Health Check

```bash
# Test Python
python3 --version

# Test requests library
python3 -c "import requests; print('✓ requests OK')"

# Test API
curl -H "x-rapidapi-host: covid-19-statistics.p.rapidapi.com" \
     -H "x-rapidapi-key: YOUR_KEY" \
     "https://covid-19-statistics.p.rapidapi.com/regions" | head
```

## License

MIT License - Free for licensed investigators and researchers

## Disclaimer

For informational and investigative purposes only. Verify critical data with WHO/CDC. Not responsible for decisions based on data.

---

**Pro Tip:** Keep this file bookmarked for quick reference during investigations!
