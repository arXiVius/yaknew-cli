import json
from datetime import datetime
from collections import Counter
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.console import Group
import urllib.parse

class YaknewLogic:
    """Handles all data loading and processing, separate from the UI."""

    def __init__(self, json_file='data.json'):
        self.data = self._load_json(json_file)

    def _load_json(self, json_file):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def search_by_name(self, name: str):
        """Searches for students by name and returns a list of dictionaries."""
        if not self.data or not name:
            return []
        return [s for s in self.data if name.lower() in s.get('Nama Lengkap Siswa', '').lower()]

    def _convert_birthdate(self, birthdate):
        if birthdate is None: return "N/A"
        try:
            date_str = str(int(birthdate))
            return f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:]}"
        except (ValueError, TypeError):
            return "Invalid Date"

    def get_formatted_details(self, student: dict):
        """Returns a rich Panel with formatted, clickable student and parent details."""
        if not student:
            return Panel("Select a student from the table to see their details here.", title="Details", border_style="dim")

        # Create Clickable Links
        email = student.get('alamat email siswa', '')
        phone = student.get('no hp siswa', '')
        address = student.get('alamat lengkap tempat tinggal (nama jalan,no rumah,rt,rw,kelurahan,kecamatan,kabupaten/kota,provinsi,kodepos)', '')
        
        email_link = f"[link=mailto:{email}]{email}[/link]" if email else "N/A"
        phone_link = f"[link=tel:{phone}]{phone}[/link]" if phone else "N/A"
        address_link = f"[link=https://www.google.com/maps/search/{urllib.parse.quote(address)}]{address}[/link]" if address else "N/A"

        s_info = Text.from_markup(f"""
[b]NISN:[/b] {student.get('no nisn', 'N/A')}
[b]Birth Date:[/b] {self._convert_birthdate(student.get('tanggal lahir'))}
[b]Gender:[/b] {student.get('jenis kelamin', 'N/A')}
[b]Email:[/b] {email_link}
[b]Phone:[/b] {phone_link}
[b]Address:[/b] {address_link}
        """)

        p_info = Text.from_markup(f"""
[b]Father's Name:[/b] {student.get('nama lengkap ayah', 'N/A')}
[b]Father's Occupation:[/b] {student.get('pekerjaan ayah', 'N/A')}
[b]Mother's Name:[/b] {student.get('nama lengkap ibu', 'N/A')}
[b]Mother's Occupation:[/b] {student.get('pekerjaan ibu', 'N/A')}
        """)

        return Panel(
            Group(
                Panel(s_info, title="[cyan]Student Info", border_style="cyan"),
                Panel(p_info, title="[magenta]Parent Info", border_style="magenta")
            ),
            title=f"[bold yellow]{student.get('Nama Lengkap Siswa', 'Unknown')}",
            border_style="yellow"
        )

    def get_stats_dashboard(self):
        """Calculates all statistics and returns a rich Group of renderables."""
        if not self.data:
            return Text("No data available to generate statistics.", justify="center")

        # --- Calculations ---
        num_students = len(self.data)
        gender_counts = Counter(s.get('jenis kelamin', 'Unknown') for s in self.data)
        
        total_age, valid_count = 0, 0
        for s in self.data:
            b_str = self._convert_birthdate(s.get('tanggal lahir'))
            try:
                birth_date = datetime.strptime(b_str, '%Y-%m-%d')
                total_age += (datetime.now() - birth_date).days / 365.25
                valid_count += 1
            except (ValueError, TypeError):
                continue
        avg_age = total_age / valid_count if valid_count > 0 else 0

        # --- Create Rich Renderables ---
        summary_table = Table.grid(padding=(0, 2))
        summary_table.add_column(style="bold cyan")
        summary_table.add_column()
        summary_table.add_row("Total Students", f"{num_students}")
        summary_table.add_row("Average Age", f"{avg_age:.1f} years")
        summary_table.add_row("Gender", ' | '.join([f'{k}: {v}' for k, v in gender_counts.items()]))
        
        hobby_counts = Counter(h.strip() for s in self.data for h in str(s.get('hobi', '')).split(','))
        hobby_table = Table(title="[b]Top Hobbies", border_style="magenta", title_justify="left")
        hobby_table.add_column("Hobby", style="cyan")
        hobby_table.add_column("Count")
        for hobby, count in hobby_counts.most_common(5):
            if hobby: hobby_table.add_row(hobby, str(count))

        return Group(
            Panel(summary_table, title="[bold green]Overall Statistics", border_style="green"),
            hobby_table
        )