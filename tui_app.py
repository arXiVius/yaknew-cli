import logging
from textual.app import App, ComposeResult
from textual.screen import Screen
from textual.widgets import Header, Footer, Input, DataTable, Static, Button
from textual.containers import Vertical, Horizontal, Center
from textual.binding import Binding

from yaknew_logic import YaknewLogic

# --- Screens ---

class WelcomeScreen(Screen):
    """The first screen the user sees, styled to match the target image."""
    
    def compose(self) -> ComposeResult:
        logo = r"""
██╗   ██╗ █████╗ ██╗  ██╗███╗   ██╗███████╗██╗    ██╗
╚██╗ ██╔╝██╔══██╗██║ ██╔╝████╗  ██║██╔════╝██║    ██║
 ╚████╔╝ ███████║█████╔╝ ██╔██╗ ██║█████╗  ██║    ██║
  ╚██╔╝  ██╔══██║██╔═██╗ ██║╚██╗██║██╔══╝  ██║    ██║
   ██║   ██║  ██║██║  ██╗██║ ╚████║███████╗███████╗██║
   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚══════╝╚══════╝╚═╝
        """
        yield Vertical(
            Center(Static(logo, id="welcome-logo")),
            Center(Static("You know the friend. We know the source.", id="welcome-subtitle")),
            Center(
                Horizontal(
                    Button("Search", id="btn_search"),
                    Button("Stats", id="btn_stats"),
                    Button("Quit", id="btn_quit"),
                    id="welcome-buttons",
                )
            ),
            id="welcome-container"
        )
        
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_search":
            self.app.push_screen(SearchScreen())
        elif event.button.id == "btn_stats":
            self.app.push_screen(StatsScreen())
        elif event.button.id == "btn_quit":
            self.app.exit()

class SearchScreen(Screen):
    """The main screen for searching and viewing student details."""

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back to Menu", show=True),
    ]

    def __init__(self):
        super().__init__()
        self.logic = YaknewLogic()
        self.search_results = []

    def compose(self) -> ComposeResult:
        yield Header()
        yield Input(placeholder="Search for a student by name...", id="search-input")
        with Horizontal(id="search-container"):
            yield DataTable(id="results-table")
            yield Static(id="details-pane")
        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.cursor_type = "row"
        table.add_columns("NISN", "Full Name", "Gender")
        self.query_one("#details-pane").update(self.logic.get_formatted_details(None))
        self.query_one(Input).focus()

    def update_details_pane(self, student_data: dict | None) -> None:
        details_pane = self.query_one("#details-pane")
        details_pane.update(self.logic.get_formatted_details(student_data))

    async def on_input_submitted(self, message: Input.Submitted) -> None:
        table = self.query_one(DataTable)
        table.clear()
        self.update_details_pane(None)
        self.search_results = self.logic.search_by_name(message.value)
        
        if self.search_results:
            for student in self.search_results:
                table.add_row(
                    str(student.get('no nisn', '')),
                    student.get('Nama Lengkap Siswa', ''),
                    student.get('jenis kelamin', '')
                )
            if len(self.search_results) == 1:
                # =========================================================
                #  THIS IS THE CORRECTED LINE THAT FIXES THE CRASH
                #  The old, incorrect code was 'table.move_cursor(row=0)'
                # =========================================================
                table.cursor_row = 0
                self.update_details_pane(self.search_results[0])
        else:
            table.add_row("No results found.")
            self.search_results = []

    async def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        if not self.search_results or event.cursor_row >= len(self.search_results):
            return
        selected_student = self.search_results[event.cursor_row]
        self.update_details_pane(selected_student)

class StatsScreen(Screen):
    """A screen to display data analytics."""
    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back to Menu", show=True),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Vertical(Static(id="stats-content"), id="stats-container")
        yield Footer()

    def on_mount(self) -> None:
        logic = YaknewLogic()
        dashboard = logic.get_stats_dashboard()
        self.query_one("#stats-content").update(dashboard)

# --- Main App ---

class YaknewTUI(App):
    """The main application class."""
    
    CSS_PATH = "yaknew.tcss"
    
    def on_exception(self, exception: Exception) -> None:
        """Called by Textual when an unhandled exception occurs."""
        logging.critical("An unhandled exception occurred in the TUI!", exc_info=True)
    
    def on_mount(self) -> None:
        """Called when app starts."""
        self.push_screen(WelcomeScreen())


if __name__ == "__main__":
    from logging_setup import setup_logging

    setup_logging()
    logging.info("Application starting up...")
    
    app = YaknewTUI()
    app.run()