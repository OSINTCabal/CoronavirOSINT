#!/usr/bin/env python3
"""
CoronavirOSINT - COVID-19 Intelligence Monitoring Tool
A comprehensive OSINT tool for tracking and analyzing COVID-19 data globally
"""

import requests
import json
import time
import os
import sys
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List, Optional

# Color codes for terminal output
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

ASCII_ART = """
            .---------.
       _    |:: [-=-] |
      | |   |_________|
      |~|
      |_|                    ,;;;;,
       I\  ,__ ,;;;, __,    ///\\\\\\\\
       I |{   / . . \   }   / "  \\\\||
       I | ) (   _   ) (    \_= _///
       I |{___'-. .-'___}\___ )_\\
       I ||~/,'~~~~~,\~~|'---((  \\
       I \ //        \\\\ |     \ \ \\
       I  \/         // |     | /-/
       I (/         (/  |     |/||\\
       I  |             |     |    |
       I  |             |     |____/
       I  :-----_o_-----:      || |
       I  | /~~|===|~~\ |      (( |
   jgs I  ||   |===|   ||      ||_/
      /^\ "~   '^^^'   ""     ((__|

	▄▖            ▘  ▄▖▄▖▄▖▖ ▖▄▖
	▌ ▛▌▛▘▛▌▛▌▀▌▌▌▌▛▘▌▌▚ ▐ ▛▖▌▐ 
	▙▖▙▌▌ ▙▌▌▌█▌▚▘▌▌ ▙▌▄▌▟▖▌▝▌▐ 
"""

class CovidAPI:
    """Handler for COVID-19 Statistics API"""
    
    BASE_URL = "https://covid-19-statistics.p.rapidapi.com"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {
            'x-rapidapi-host': 'covid-19-statistics.p.rapidapi.com',
            'x-rapidapi-key': api_key
        }
    
    def get_regions(self) -> Optional[List[Dict]]:
        """Get all available regions"""
        try:
            response = requests.get(
                f"{self.BASE_URL}/regions",
                headers=self.headers,
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return data.get('data', [])
            return None
        except Exception as e:
            print(f"{Colors.RED}Error fetching regions: {e}{Colors.END}")
            return None
    
    def get_provinces(self, iso_code: str) -> Optional[List[Dict]]:
        """Get provinces for a specific country"""
        try:
            response = requests.get(
                f"{self.BASE_URL}/provinces",
                headers=self.headers,
                params={'iso': iso_code},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return data.get('data', [])
            return None
        except Exception as e:
            print(f"{Colors.RED}Error fetching provinces: {e}{Colors.END}")
            return None
    
    def get_total_reports(self, date: Optional[str] = None) -> Optional[Dict]:
        """Get total global reports for a specific date"""
        try:
            params = {}
            if date:
                params['date'] = date
            
            response = requests.get(
                f"{self.BASE_URL}/reports/total",
                headers=self.headers,
                params=params,
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return data.get('data', {})
            return None
        except Exception as e:
            print(f"{Colors.RED}Error fetching total reports: {e}{Colors.END}")
            return None
    
    def get_reports(self, **kwargs) -> Optional[List[Dict]]:
        """Get detailed reports with filters"""
        try:
            response = requests.get(
                f"{self.BASE_URL}/reports",
                headers=self.headers,
                params=kwargs,
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return data.get('data', [])
            return None
        except Exception as e:
            print(f"{Colors.RED}Error fetching reports: {e}{Colors.END}")
            return None


class CoronavirOSINT:
    """Main COVID-19 OSINT monitoring application"""
    
    def __init__(self):
        self.api_key = "d4c94601b8msh79d994f9ac7e748p1b19b0jsnf9633ab98bc9"
        self.api = CovidAPI(self.api_key)
        self.regions_cache = []
        self.historical_data = defaultdict(list)
        self.running = True
        self.data_file = "coronavirosint_data.json"
        
        # Load existing data on startup
        self.load_historical_data()
    
    def clear_screen(self):
        """Clear terminal screen"""
        os.system('clear' if os.name != 'nt' else 'cls')
    
    def load_historical_data(self):
        """Load historical data from disk if it exists"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                
                # Convert ISO timestamp strings back to datetime objects
                for key, points in data.items():
                    for point in points:
                        point['timestamp'] = datetime.fromisoformat(point['timestamp'])
                    self.historical_data[key] = points
                
                total_points = sum(len(points) for points in self.historical_data.values())
                print(f"{Colors.GREEN}[✓] Loaded {total_points} historical data points from {self.data_file}{Colors.END}")
                time.sleep(1)
            except Exception as e:
                print(f"{Colors.YELLOW}[!] Could not load historical data: {e}{Colors.END}")
                print(f"{Colors.YELLOW}[!] Starting with fresh data{Colors.END}")
                time.sleep(1)
    
    def save_historical_data(self):
        """Save historical data to disk"""
        try:
            # Convert datetime objects to ISO strings for JSON serialization
            save_data = {}
            for key, points in self.historical_data.items():
                save_data[key] = []
                for point in points:
                    point_copy = point.copy()
                    point_copy['timestamp'] = point['timestamp'].isoformat()
                    save_data[key].append(point_copy)
            
            with open(self.data_file, 'w') as f:
                json.dump(save_data, f, indent=2)
            
            total_points = sum(len(points) for points in self.historical_data.values())
            print(f"{Colors.GREEN}[✓] Saved {total_points} data points to {self.data_file}{Colors.END}")
        except Exception as e:
            print(f"{Colors.RED}[✗] Error saving historical data: {e}{Colors.END}")

    
    def print_header(self):
        """Print ASCII art header"""
        print(f"{Colors.CYAN}{ASCII_ART}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.YELLOW}{'='*70}{Colors.END}")
        print(f"{Colors.BOLD}COVID-19 OSINT Intelligence Platform{Colors.END}".center(70))
        print(f"{Colors.BOLD}{Colors.YELLOW}{'='*70}{Colors.END}\n")
    
    def print_menu(self):
        """Print main menu"""
        menu_items = [
            "1. Live Global Dashboard (Auto-Refresh)",
            "2. Country/Region Comparison",
            "3. Search Specific Location",
            "4. Historical Trend Analysis",
            "5. Top Affected Regions",
            "6. Province/State Breakdown",
            "7. Export Data (JSON)",
            "8. Exit"
        ]
        
        print(f"\n{Colors.BOLD}{Colors.CYAN}Main Menu:{Colors.END}\n")
        for item in menu_items:
            print(f"  {Colors.GREEN}{item}{Colors.END}")
        print()
    
    def format_number(self, num: int) -> str:
        """Format number with commas"""
        return f"{num:,}" if num else "0"
    
    def calculate_change(self, current: int, previous: int) -> tuple:
        """Calculate change and percentage"""
        change = current - previous
        if previous > 0:
            percent = (change / previous) * 100
        else:
            percent = 0
        return change, percent
    
    def print_stat_box(self, title: str, value: int, change: int = None, 
                       percent: float = None, color: str = Colors.WHITE):
        """Print a formatted statistics box"""
        box_width = 35
        
        print(f"{Colors.BOLD}{color}┌{'─' * (box_width - 2)}┐{Colors.END}")
        print(f"{Colors.BOLD}{color}│ {title:<{box_width - 4}} │{Colors.END}")
        print(f"{Colors.BOLD}{color}├{'─' * (box_width - 2)}┤{Colors.END}")
        
        value_str = self.format_number(value)
        print(f"{color}│ {Colors.BOLD}{value_str:>{box_width - 4}}{Colors.END}{color} │{Colors.END}")
        
        if change is not None and percent is not None:
            arrow = "↑" if change > 0 else "↓" if change < 0 else "→"
            change_color = Colors.RED if change > 0 else Colors.GREEN if change < 0 else Colors.YELLOW
            change_str = f"{arrow} {self.format_number(abs(change))} ({abs(percent):.2f}%)"
            print(f"{color}│ {change_color}{change_str:^{box_width - 4}}{Colors.END}{color} │{Colors.END}")
        
        print(f"{Colors.BOLD}{color}└{'─' * (box_width - 2)}┘{Colors.END}")
    
    def create_bar_chart(self, data: List[tuple], max_width: int = 50, 
                        title: str = ""):
        """Create terminal bar chart"""
        if not data:
            return
        
        print(f"\n{Colors.BOLD}{Colors.CYAN}{title}{Colors.END}\n")
        
        max_value = max(value for _, value in data) if data else 1
        
        for label, value in data[:10]:  # Show top 10
            bar_width = int((value / max_value) * max_width) if max_value > 0 else 0
            bar = "█" * bar_width
            
            # Color based on value
            if value > max_value * 0.7:
                color = Colors.RED
            elif value > max_value * 0.4:
                color = Colors.YELLOW
            else:
                color = Colors.GREEN
            
            print(f"{label:<20} {color}{bar}{Colors.END} {self.format_number(value)}")
    
    def live_global_dashboard(self, refresh_rate: int = 30):
        """Display live global dashboard with auto-refresh"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}Starting Live Global Dashboard...{Colors.END}")
        print(f"{Colors.YELLOW}Refresh Rate: {refresh_rate} seconds | Press Ctrl+C to return to menu{Colors.END}")
        
        # Auto-save counter
        save_counter = 0
        save_interval = 5  # Save every 5 refreshes
        
        if self.historical_data['global']:
            print(f"{Colors.GREEN}Continuing from {len(self.historical_data['global'])} existing data points{Colors.END}")
        
        print()
        
        previous_data = None
        
        try:
            while True:
                self.clear_screen()
                self.print_header()
                
                print(f"{Colors.BOLD}{Colors.CYAN}╔{'═' * 68}╗{Colors.END}")
                print(f"{Colors.BOLD}{Colors.CYAN}║{' LIVE GLOBAL COVID-19 DASHBOARD ':^68}║{Colors.END}")
                print(f"{Colors.BOLD}{Colors.CYAN}╚{'═' * 68}╝{Colors.END}\n")
                
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"{Colors.BOLD}Last Updated: {Colors.GREEN}{current_time}{Colors.END}")
                print(f"{Colors.BOLD}Data Points: {Colors.CYAN}{len(self.historical_data['global'])}{Colors.END}\n")
                
                # Fetch current data
                data = self.api.get_total_reports()
                
                if data:
                    confirmed = data.get('confirmed', 0)
                    deaths = data.get('deaths', 0)
                    recovered = data.get('recovered', 0)
                    active = data.get('active', 0)
                    
                    # Calculate changes if we have previous data
                    if previous_data:
                        conf_change, conf_percent = self.calculate_change(
                            confirmed, previous_data.get('confirmed', 0))
                        death_change, death_percent = self.calculate_change(
                            deaths, previous_data.get('deaths', 0))
                        rec_change, rec_percent = self.calculate_change(
                            recovered, previous_data.get('recovered', 0))
                        active_change, active_percent = self.calculate_change(
                            active, previous_data.get('active', 0))
                    else:
                        conf_change = death_change = rec_change = active_change = None
                        conf_percent = death_percent = rec_percent = active_percent = None
                    
                    # Print statistics in a grid
                    print(f"{Colors.BOLD}Global Statistics:{Colors.END}\n")
                    
                    self.print_stat_box("Total Confirmed Cases", confirmed, 
                                       conf_change, conf_percent, Colors.YELLOW)
                    print()
                    
                    self.print_stat_box("Total Deaths", deaths, 
                                       death_change, death_percent, Colors.RED)
                    print()
                    
                    self.print_stat_box("Total Recovered", recovered, 
                                       rec_change, rec_percent, Colors.GREEN)
                    print()
                    
                    self.print_stat_box("Active Cases", active, 
                                       active_change, active_percent, Colors.BLUE)
                    
                    # Calculate mortality and recovery rates
                    if confirmed > 0:
                        mortality_rate = (deaths / confirmed) * 100
                        recovery_rate = (recovered / confirmed) * 100
                        
                        print(f"\n{Colors.BOLD}Rates:{Colors.END}")
                        print(f"  Mortality Rate: {Colors.RED}{mortality_rate:.2f}%{Colors.END}")
                        print(f"  Recovery Rate: {Colors.GREEN}{recovery_rate:.2f}%{Colors.END}")
                    
                    # Store for next comparison
                    previous_data = data
                    
                    # Store historical data
                    timestamp = datetime.now()
                    self.historical_data['global'].append({
                        'timestamp': timestamp,
                        'confirmed': confirmed,
                        'deaths': deaths,
                        'recovered': recovered,
                        'active': active
                    })
                    
                    # Auto-save periodically
                    save_counter += 1
                    if save_counter >= save_interval:
                        print(f"\n{Colors.CYAN}💾 Auto-saving data...{Colors.END}", end='', flush=True)
                        self.save_historical_data()
                        save_counter = 0
                        time.sleep(0.5)
                    
                else:
                    print(f"{Colors.RED}Unable to fetch data. Retrying...{Colors.END}")
                
                print(f"\n{Colors.YELLOW}Next refresh in {refresh_rate} seconds...{Colors.END}")
                time.sleep(refresh_rate)
                
        except KeyboardInterrupt:
            print(f"\n\n{Colors.CYAN}💾 Saving data before exit...{Colors.END}")
            self.save_historical_data()
            print(f"{Colors.CYAN}Returning to main menu...{Colors.END}")
            time.sleep(1)
    
    def compare_countries(self):
        """Compare multiple countries side by side"""
        self.clear_screen()
        self.print_header()
        
        print(f"{Colors.BOLD}{Colors.CYAN}Country/Region Comparison{Colors.END}\n")
        
        # Get available regions if not cached
        if not self.regions_cache:
            print(f"{Colors.YELLOW}Loading regions...{Colors.END}")
            self.regions_cache = self.api.get_regions() or []
        
        if not self.regions_cache:
            print(f"{Colors.RED}Unable to load regions.{Colors.END}")
            input("\nPress Enter to continue...")
            return
        
        # Display available regions
        print(f"{Colors.BOLD}Available Regions (ISO Codes):{Colors.END}\n")
        
        # Group by continent if available
        regions_by_iso = {}
        for region in self.regions_cache:
            iso = region.get('iso', 'N/A')
            name = region.get('name', 'Unknown')
            regions_by_iso[iso] = name
        
        # Display in columns
        items = list(regions_by_iso.items())
        for i in range(0, len(items), 3):
            row = items[i:i+3]
            for iso, name in row:
                print(f"  {Colors.GREEN}{iso:5}{Colors.END} - {name:<25}", end="")
            print()
        
        print(f"\n{Colors.YELLOW}Enter country ISO codes separated by commas (e.g., USA,CHN,ITA):{Colors.END}")
        print(f"{Colors.YELLOW}Or press Enter to compare top 10 affected countries{Colors.END}")
        
        choice = input(f"\n{Colors.CYAN}> {Colors.END}").strip()
        
        if not choice:
            # Show top 10 affected countries
            print(f"\n{Colors.YELLOW}Fetching top affected countries...{Colors.END}\n")
            
            # Get reports for all regions
            all_reports = []
            for region in self.regions_cache[:50]:  # Limit to avoid too many API calls
                iso = region.get('iso')
                if iso:
                    reports = self.api.get_reports(iso=iso)
                    if reports:
                        total_confirmed = sum(r.get('confirmed', 0) for r in reports)
                        total_deaths = sum(r.get('deaths', 0) for r in reports)
                        total_recovered = sum(r.get('recovered', 0) for r in reports)
                        
                        all_reports.append({
                            'name': region.get('name', iso),
                            'iso': iso,
                            'confirmed': total_confirmed,
                            'deaths': total_deaths,
                            'recovered': total_recovered
                        })
            
            # Sort by confirmed cases
            all_reports.sort(key=lambda x: x['confirmed'], reverse=True)
            
            # Display top 10
            print(f"\n{Colors.BOLD}{Colors.CYAN}Top 10 Most Affected Countries:{Colors.END}\n")
            print(f"{Colors.BOLD}{'Rank':<6}{'Country':<20}{'Confirmed':>15}{'Deaths':>15}{'Recovered':>15}{Colors.END}")
            print(f"{Colors.YELLOW}{'─' * 71}{Colors.END}")
            
            for i, report in enumerate(all_reports[:10], 1):
                print(f"{i:<6}{report['name']:<20}"
                     f"{Colors.YELLOW}{self.format_number(report['confirmed']):>15}{Colors.END}"
                     f"{Colors.RED}{self.format_number(report['deaths']):>15}{Colors.END}"
                     f"{Colors.GREEN}{self.format_number(report['recovered']):>15}{Colors.END}")
            
            # Create bar chart for top 10
            chart_data = [(r['name'], r['confirmed']) for r in all_reports[:10]]
            self.create_bar_chart(chart_data, title="Confirmed Cases Comparison")
            
        else:
            # Compare specific countries
            iso_codes = [code.strip().upper() for code in choice.split(',')]
            
            print(f"\n{Colors.YELLOW}Fetching data for: {', '.join(iso_codes)}{Colors.END}\n")
            
            comparison_data = []
            
            for iso in iso_codes:
                reports = self.api.get_reports(iso=iso)
                if reports:
                    total_confirmed = sum(r.get('confirmed', 0) for r in reports)
                    total_deaths = sum(r.get('deaths', 0) for r in reports)
                    total_recovered = sum(r.get('recovered', 0) for r in reports)
                    total_active = sum(r.get('active', 0) for r in reports)
                    
                    # Get country name
                    country_name = regions_by_iso.get(iso, iso)
                    
                    comparison_data.append({
                        'iso': iso,
                        'name': country_name,
                        'confirmed': total_confirmed,
                        'deaths': total_deaths,
                        'recovered': total_recovered,
                        'active': total_active
                    })
            
            if comparison_data:
                # Display comparison table
                print(f"{Colors.BOLD}{'Country':<20}{'Confirmed':>15}{'Deaths':>15}{'Recovered':>15}{'Active':>15}{Colors.END}")
                print(f"{Colors.YELLOW}{'─' * 80}{Colors.END}")
                
                for data in comparison_data:
                    print(f"{data['name']:<20}"
                         f"{Colors.YELLOW}{self.format_number(data['confirmed']):>15}{Colors.END}"
                         f"{Colors.RED}{self.format_number(data['deaths']):>15}{Colors.END}"
                         f"{Colors.GREEN}{self.format_number(data['recovered']):>15}{Colors.END}"
                         f"{Colors.BLUE}{self.format_number(data['active']):>15}{Colors.END}")
                
                # Show mortality and recovery rates
                print(f"\n{Colors.BOLD}Mortality & Recovery Rates:{Colors.END}\n")
                print(f"{'Country':<20}{'Mortality Rate':>20}{'Recovery Rate':>20}")
                print(f"{Colors.YELLOW}{'─' * 60}{Colors.END}")
                
                for data in comparison_data:
                    if data['confirmed'] > 0:
                        mortality = (data['deaths'] / data['confirmed']) * 100
                        recovery = (data['recovered'] / data['confirmed']) * 100
                    else:
                        mortality = recovery = 0
                    
                    print(f"{data['name']:<20}"
                         f"{Colors.RED}{mortality:>19.2f}%{Colors.END}"
                         f"{Colors.GREEN}{recovery:>19.2f}%{Colors.END}")
                
                # Create comparison chart
                chart_data = [(d['name'], d['confirmed']) for d in comparison_data]
                self.create_bar_chart(chart_data, title="Confirmed Cases Comparison")
            else:
                print(f"{Colors.RED}No data found for specified countries.{Colors.END}")
        
        input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
    
    def search_location(self):
        """Search for specific location"""
        self.clear_screen()
        self.print_header()
        
        print(f"{Colors.BOLD}{Colors.CYAN}Search Specific Location{Colors.END}\n")
        
        print(f"{Colors.YELLOW}Enter search parameters:{Colors.END}\n")
        
        iso = input(f"  Country ISO Code (e.g., USA): {Colors.CYAN}").strip().upper()
        if not iso:
            print(f"{Colors.RED}ISO code is required.{Colors.END}")
            input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
            return
        
        region = input(f"{Colors.END}  Region/Province (optional): {Colors.CYAN}").strip()
        city = input(f"{Colors.END}  City (optional): {Colors.CYAN}").strip()
        
        print(f"\n{Colors.YELLOW}Searching...{Colors.END}\n")
        
        params = {'iso': iso}
        if region:
            params['region_province'] = region
        if city:
            params['city_name'] = city
        
        reports = self.api.get_reports(**params)
        
        if reports:
            print(f"{Colors.GREEN}Found {len(reports)} result(s){Colors.END}\n")
            
            for i, report in enumerate(reports, 1):
                print(f"{Colors.BOLD}{Colors.CYAN}Result #{i}:{Colors.END}")
                print(f"{Colors.YELLOW}{'─' * 50}{Colors.END}")
                
                region_name = report.get('region', {}).get('name', 'N/A')
                province = report.get('region', {}).get('province', 'N/A')
                city_name = report.get('region', {}).get('cities', [{}])[0].get('name', 'N/A') if report.get('region', {}).get('cities') else 'N/A'
                
                print(f"  Region: {region_name}")
                print(f"  Province: {province}")
                print(f"  City: {city_name}")
                print(f"  Date: {report.get('date', 'N/A')}")
                print()
                
                confirmed = report.get('confirmed', 0)
                deaths = report.get('deaths', 0)
                recovered = report.get('recovered', 0)
                active = report.get('active', 0)
                
                print(f"  {Colors.YELLOW}Confirmed: {self.format_number(confirmed)}{Colors.END}")
                print(f"  {Colors.RED}Deaths: {self.format_number(deaths)}{Colors.END}")
                print(f"  {Colors.GREEN}Recovered: {self.format_number(recovered)}{Colors.END}")
                print(f"  {Colors.BLUE}Active: {self.format_number(active)}{Colors.END}")
                
                if confirmed > 0:
                    mortality = (deaths / confirmed) * 100
                    recovery = (recovered / confirmed) * 100
                    print(f"\n  Mortality Rate: {Colors.RED}{mortality:.2f}%{Colors.END}")
                    print(f"  Recovery Rate: {Colors.GREEN}{recovery:.2f}%{Colors.END}")
                
                print()
        else:
            print(f"{Colors.RED}No results found.{Colors.END}")
        
        input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
    
    def historical_trends(self):
        """Display historical trend analysis"""
        self.clear_screen()
        self.print_header()
        
        print(f"{Colors.BOLD}{Colors.CYAN}Historical Trend Analysis{Colors.END}\n")
        
        if not self.historical_data['global']:
            print(f"{Colors.YELLOW}No historical data collected yet.{Colors.END}")
            print(f"{Colors.YELLOW}Run the Live Global Dashboard first to collect data.{Colors.END}")
            input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
            return
        
        # Display trend chart for collected data
        data_points = self.historical_data['global']
        
        print(f"{Colors.BOLD}Total Data Points Collected: {len(data_points)}{Colors.END}")
        
        # Show data collection time range
        first_timestamp = data_points[0]['timestamp']
        last_timestamp = data_points[-1]['timestamp']
        
        print(f"{Colors.BOLD}Data Collection Period:{Colors.END}")
        print(f"  First: {Colors.CYAN}{first_timestamp.strftime('%Y-%m-%d %H:%M:%S')}{Colors.END}")
        print(f"  Last:  {Colors.CYAN}{last_timestamp.strftime('%Y-%m-%d %H:%M:%S')}{Colors.END}")
        
        time_span = (last_timestamp - first_timestamp).total_seconds()
        if time_span < 3600:
            time_str = f"{time_span / 60:.0f} minutes"
        elif time_span < 86400:
            time_str = f"{time_span / 3600:.1f} hours"
        else:
            time_str = f"{time_span / 86400:.1f} days"
        
        print(f"  Span:  {Colors.GREEN}{time_str}{Colors.END}\n")
        
        if len(data_points) >= 2:
            # Show trend
            first = data_points[0]
            last = data_points[-1]
            
            print(f"{Colors.BOLD}Overall Trend Analysis:{Colors.END}\n")
            
            conf_change = last['confirmed'] - first['confirmed']
            death_change = last['deaths'] - first['deaths']
            rec_change = last['recovered'] - first['recovered']
            
            print(f"  Confirmed Cases Change: {Colors.YELLOW}{self.format_number(conf_change):>15}{Colors.END}")
            print(f"  Deaths Change:          {Colors.RED}{self.format_number(death_change):>15}{Colors.END}")
            print(f"  Recovered Change:       {Colors.GREEN}{self.format_number(rec_change):>15}{Colors.END}")
            
            # Simple sparkline for confirmed cases
            print(f"\n{Colors.BOLD}Confirmed Cases Trend:{Colors.END}")
            values = [d['confirmed'] for d in data_points]
            self.create_sparkline(values)
            
            print(f"\n{Colors.BOLD}Deaths Trend:{Colors.END}")
            death_values = [d['deaths'] for d in data_points]
            self.create_sparkline(death_values, color=Colors.RED)
            
            print(f"\n{Colors.BOLD}Recovered Trend:{Colors.END}")
            rec_values = [d['recovered'] for d in data_points]
            self.create_sparkline(rec_values, color=Colors.GREEN)
        
        print(f"\n{Colors.CYAN}💾 Data is automatically saved to: {self.data_file}{Colors.END}")
        print(f"{Colors.CYAN}   It will persist across sessions!{Colors.END}")
        
        input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
    
    def create_sparkline(self, values: List[int], width: int = 60, color: str = Colors.YELLOW):
        """Create a simple ASCII sparkline"""
        if not values:
            return
        
        min_val = min(values)
        max_val = max(values)
        
        if max_val == min_val:
            print(f"  {color}{'─' * width}{Colors.END}")
            return
        
        # Normalize values to 0-8 range for vertical bars
        chars = ['_', '▁', '▂', '▃', '▄', '▅', '▆', '▇', '█']
        
        normalized = []
        for val in values:
            norm = int(((val - min_val) / (max_val - min_val)) * 8)
            normalized.append(chars[norm])
        
        # Print sparkline
        print(f"  {color}{''.join(normalized[:width])}{Colors.END}")
        print(f"  Min: {self.format_number(min_val)} | Max: {self.format_number(max_val)}")
    
    def province_breakdown(self):
        """Show province/state breakdown for a country"""
        self.clear_screen()
        self.print_header()
        
        print(f"{Colors.BOLD}{Colors.CYAN}Province/State Breakdown{Colors.END}\n")
        
        iso = input(f"Enter country ISO code (e.g., USA, CHN, ITA): {Colors.CYAN}").strip().upper()
        
        if not iso:
            print(f"{Colors.RED}ISO code is required.{Colors.END}")
            input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
            return
        
        print(f"\n{Colors.YELLOW}Fetching provinces for {iso}...{Colors.END}\n")
        
        provinces = self.api.get_provinces(iso)
        
        if provinces:
            print(f"{Colors.GREEN}Found {len(provinces)} province(s){Colors.END}\n")
            
            print(f"{Colors.BOLD}Available Provinces:{Colors.END}\n")
            for i, prov in enumerate(provinces, 1):
                print(f"  {i}. {prov.get('province', 'N/A')}")
            
            # Get detailed stats for each province
            print(f"\n{Colors.YELLOW}Fetching detailed statistics...{Colors.END}\n")
            
            province_data = []
            
            for prov in provinces[:20]:  # Limit to first 20 to avoid too many API calls
                prov_name = prov.get('province')
                if prov_name:
                    reports = self.api.get_reports(iso=iso, region_province=prov_name)
                    if reports:
                        total_confirmed = sum(r.get('confirmed', 0) for r in reports)
                        total_deaths = sum(r.get('deaths', 0) for r in reports)
                        total_recovered = sum(r.get('recovered', 0) for r in reports)
                        
                        province_data.append({
                            'name': prov_name,
                            'confirmed': total_confirmed,
                            'deaths': total_deaths,
                            'recovered': total_recovered
                        })
            
            if province_data:
                # Sort by confirmed cases
                province_data.sort(key=lambda x: x['confirmed'], reverse=True)
                
                print(f"{Colors.BOLD}{'Province':<25}{'Confirmed':>15}{'Deaths':>15}{'Recovered':>15}{Colors.END}")
                print(f"{Colors.YELLOW}{'─' * 70}{Colors.END}")
                
                for data in province_data[:15]:  # Show top 15
                    print(f"{data['name']:<25}"
                         f"{Colors.YELLOW}{self.format_number(data['confirmed']):>15}{Colors.END}"
                         f"{Colors.RED}{self.format_number(data['deaths']):>15}{Colors.END}"
                         f"{Colors.GREEN}{self.format_number(data['recovered']):>15}{Colors.END}")
                
                # Create bar chart
                chart_data = [(d['name'], d['confirmed']) for d in province_data[:10]]
                self.create_bar_chart(chart_data, title="Top Provinces by Confirmed Cases")
            else:
                print(f"{Colors.RED}No detailed data available.{Colors.END}")
        else:
            print(f"{Colors.RED}No provinces found for {iso}.{Colors.END}")
        
        input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
    
    def export_data(self):
        """Export collected data to JSON"""
        self.clear_screen()
        self.print_header()
        
        print(f"{Colors.BOLD}{Colors.CYAN}Export Data to JSON{Colors.END}\n")
        
        if not self.historical_data['global']:
            print(f"{Colors.YELLOW}No data to export.{Colors.END}")
            print(f"{Colors.YELLOW}Run the Live Global Dashboard first to collect data.{Colors.END}")
            input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"covid19_export_{timestamp}.json"
        
        # Prepare data for export
        export_data = {
            'export_timestamp': timestamp,
            'data_points': len(self.historical_data['global']),
            'collection_start': self.historical_data['global'][0]['timestamp'].isoformat(),
            'collection_end': self.historical_data['global'][-1]['timestamp'].isoformat(),
            'global_data': []
        }
        
        for point in self.historical_data['global']:
            export_data['global_data'].append({
                'timestamp': point['timestamp'].isoformat(),
                'confirmed': point['confirmed'],
                'deaths': point['deaths'],
                'recovered': point['recovered'],
                'active': point['active']
            })
        
        try:
            with open(filename, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            print(f"{Colors.GREEN}✓ Data successfully exported to: {filename}{Colors.END}")
            print(f"{Colors.YELLOW}  Total data points: {len(self.historical_data['global'])}{Colors.END}")
            
            # Show time span
            first = self.historical_data['global'][0]['timestamp']
            last = self.historical_data['global'][-1]['timestamp']
            time_span = (last - first).total_seconds()
            
            if time_span < 3600:
                time_str = f"{time_span / 60:.0f} minutes"
            elif time_span < 86400:
                time_str = f"{time_span / 3600:.1f} hours"
            else:
                time_str = f"{time_span / 86400:.1f} days"
            
            print(f"{Colors.YELLOW}  Time span: {time_str}{Colors.END}\n")
            
            print(f"{Colors.CYAN}ℹ️  Note: Data also auto-saved to {self.data_file}{Colors.END}")
            print(f"{Colors.CYAN}   and will persist across sessions{Colors.END}")
            
        except Exception as e:
            print(f"{Colors.RED}Error exporting data: {e}{Colors.END}")
        
        input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
    
    def run(self):
        """Main application loop"""
        while self.running:
            self.clear_screen()
            self.print_header()
            self.print_menu()
            
            choice = input(f"{Colors.BOLD}Select an option: {Colors.CYAN}").strip()
            print(Colors.END)
            
            if choice == '1':
                self.live_global_dashboard()
            elif choice == '2':
                self.compare_countries()
            elif choice == '3':
                self.search_location()
            elif choice == '4':
                self.historical_trends()
            elif choice == '5':
                self.compare_countries()  # Shows top affected by default
            elif choice == '6':
                self.province_breakdown()
            elif choice == '7':
                self.export_data()
            elif choice == '8':
                print(f"\n{Colors.CYAN}💾 Saving data before exit...{Colors.END}")
                self.save_historical_data()
                print(f"{Colors.CYAN}Exiting CoronavirOSINT...{Colors.END}")
                print(f"{Colors.YELLOW}Stay safe and informed!{Colors.END}\n")
                self.running = False
            else:
                print(f"{Colors.RED}Invalid option. Please try again.{Colors.END}")
                time.sleep(1)


def main():
    """Entry point"""
    app = None
    try:
        app = CoronavirOSINT()
        app.run()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.CYAN}💾 Saving data before exit...{Colors.END}")
        if app:
            app.save_historical_data()
        print(f"{Colors.CYAN}Program interrupted. Exiting...{Colors.END}\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.RED}Fatal error: {e}{Colors.END}\n")
        if app:
            print(f"{Colors.CYAN}💾 Attempting to save data...{Colors.END}")
            try:
                app.save_historical_data()
            except:
                pass
        sys.exit(1)


if __name__ == "__main__":
    main()
