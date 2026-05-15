"""Rich CLI interface for Medical Document Processing Assistant."""

import sys
from typing import Optional

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt
from rich.markdown import Markdown
from rich.spinner import Spinner
from rich.live import Live
from rich.text import Text

console = Console()


class MedicalCLI:
    """Interactive CLI with rich output."""

    def __init__(self, agent, registry=None, prompt_manager=None):
        self.agent = agent
        self.registry = registry
        self.prompt_manager = prompt_manager

    def show_welcome(self):
        """Display welcome banner."""
        welcome_text = Text()
        welcome_text.append("Medical Document Processing Assistant", style="bold cyan")
        welcome_text.append("\n\n")
        welcome_text.append("AI-powered medical document processing with standardized coding\n", style="dim")
        welcome_text.append("ICD-10 | RxNorm | SNOMED CT", style="bold green")

        console.print(Panel(
            welcome_text,
            border_style="cyan",
            padding=(1, 2),
        ))

    def show_menu(self):
        """Display main menu."""
        console.print()
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Key", style="bold yellow", width=4)
        table.add_column("Description")

        table.add_row("1", "Process a document (PDF/image)")
        table.add_row("2", "Process clinical note (text input)")
        table.add_row("3", "Process sample clinical note")
        table.add_row("4", "List available tools")
        table.add_row("5", "List system prompts")
        table.add_row("6", "Exit")

        console.print(Panel(table, title="[bold]Menu[/bold]", border_style="blue"))

    def show_tool_list(self):
        """Display available tools in a table."""
        if not self.registry:
            console.print("[yellow]Tool registry not available[/yellow]")
            return

        table = Table(title="Available Tools", show_lines=True)
        table.add_column("Tool", style="cyan", min_width=20)
        table.add_column("Category", style="green", min_width=15)

        for category in self.registry.get_categories():
            for tool_name in self.registry.list_by_category(category):
                table.add_row(tool_name, category)

        console.print(table)
        console.print(f"\n[bold]Total:[/bold] {len(self.registry)} tools registered")

    def show_prompt_list(self):
        """Display available system prompts."""
        if not self.prompt_manager:
            console.print("[yellow]Prompt manager not available[/yellow]")
            return

        table = Table(title="System Prompts", show_lines=True)
        table.add_column("Name", style="cyan", min_width=20)
        table.add_column("Description", min_width=30)
        table.add_column("Tools Hint", style="dim")

        for prompt_info in self.prompt_manager.list_prompts():
            table.add_row(
                prompt_info["name"],
                prompt_info["description"],
                prompt_info["tools_hint"],
            )

        console.print(table)

    def show_result(self, result: str):
        """Display agent result with formatting."""
        console.print()
        try:
            # Try rendering as markdown
            console.print(Panel(
                Markdown(result),
                title="[bold green]Result[/bold green]",
                border_style="green",
                padding=(1, 2),
            ))
        except Exception:
            # Fallback to plain text
            console.print(Panel(
                result,
                title="[bold green]Result[/bold green]",
                border_style="green",
                padding=(1, 2),
            ))

    def show_error(self, message: str):
        """Display error message."""
        console.print(f"[bold red]Error:[/bold red] {message}")

    def show_info(self, message: str):
        """Display info message."""
        console.print(f"[bold blue]Info:[/bold blue] {message}")

    def get_input(self, prompt: str = "Enter choice") -> str:
        """Get user input with styled prompt."""
        return Prompt.ask(f"[bold cyan]{prompt}[/bold cyan]")

    def get_multiline_input(self) -> str:
        """Get multi-line text input."""
        console.print("[dim]Enter clinical note (press Enter twice to finish):[/dim]")
        lines = []
        empty_count = 0
        while True:
            try:
                line = input()
                if line.strip() == "":
                    empty_count += 1
                    if empty_count >= 2:
                        break
                    lines.append(line)
                else:
                    empty_count = 0
                    lines.append(line)
            except EOFError:
                break

        return "\n".join(lines).strip()

    def process_with_spinner(self, prompt: str, operation_name: str = "Processing"):
        """Run the agent with a spinner animation."""
        with console.status(f"[bold green]{operation_name}...[/bold green]", spinner="dots"):
            return self.agent(prompt)

    def run_interactive(self):
        """Main interactive loop."""
        self.show_welcome()

        while True:
            self.show_menu()

            try:
                choice = self.get_input("Enter choice (1-6)")
            except (KeyboardInterrupt, EOFError):
                console.print("\n[bold]Goodbye![/bold]")
                break

            if choice == "1":
                file_path = self.get_input("Enter file path")
                import os
                if not os.path.exists(file_path):
                    self.show_error(f"File '{file_path}' not found.")
                    continue

                response = self.process_with_spinner(
                    f"Process this medical document and extract diagnoses, medications, treatments with codes: {file_path}",
                    "Processing document"
                )
                self.show_result(str(response))

            elif choice == "2":
                clinical_note = self.get_multiline_input()
                if not clinical_note:
                    self.show_error("Empty clinical note.")
                    continue

                response = self.process_with_spinner(
                    f"Process this clinical note and extract diagnoses, medications, treatments with codes: {clinical_note}",
                    "Analyzing clinical note"
                )
                self.show_result(str(response))

            elif choice == "3":
                clinical_note = """
                Carlie had a seizure 2 weeks ago. She is complaining of frequent headaches
                Nausea is also present. She also complains of eye trouble with blurry vision
                Meds: Topamax 50 mgs at breakfast daily,
                Send referral order to neurologist
                Follow-up as scheduled
                """
                response = self.process_with_spinner(
                    f"Process this clinical note and extract diagnoses, medications, treatments with codes: {clinical_note}",
                    "Analyzing sample note"
                )
                self.show_result(str(response))

            elif choice == "4":
                self.show_tool_list()

            elif choice == "5":
                self.show_prompt_list()

            elif choice == "6":
                console.print("\n[bold]Goodbye![/bold]")
                break

            else:
                self.show_error("Invalid choice. Please enter 1-6.")

        # Print metrics if available
        try:
            metrics = self.agent.event_loop_metrics
            console.print(f"\n[dim]Session metrics: {metrics}[/dim]")
        except Exception:
            pass
