"""GBP/EUR exchange-rate risk analysis.

Historical educational model using Bank of England series XUMLERS.
The contingency buffer is calibrated before 2020 and tested on later data.
This is a historical backtest, not a forecast or trading strategy.
"""

import csv
import math
from datetime import datetime
from pathlib import Path

CSV_PATH = Path(__file__).with_name("gbp_eur.csv")
CUTOFF = datetime(2020, 1, 1).date()


def load_rates():
    """Read, validate and sort monthly EUR-per-GBP exchange rates."""
    rates = []

    with CSV_PATH.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        next(reader)  # Skip the column headings.

        for row in reader:
            if not row or not row[0].strip():
                continue

            date = datetime.strptime(row[0].strip(), "%d %b %y").date()
            rate = float(row[1])

            if not math.isfinite(rate) or rate <= 0:
                raise ValueError(f"Invalid exchange rate on {date}")

            rates.append((date, rate))

    rates.sort()

    # Check for missing or duplicated months.
    for i in range(1, len(rates)):
        previous, current = rates[i - 1][0], rates[i][0]
        month_difference = (
            (current.year - previous.year) * 12
            + current.month - previous.month
        )
        if month_difference != 1:
            raise ValueError(f"Missing or duplicated month near {current}")

    if len(rates) < 2:
        raise ValueError("Not enough exchange-rate data.")

    return rates


def percentile_inc(values, target):
    """Calculate an inclusive percentile by linear interpolation."""
    values = sorted(values)
    position = (len(values) - 1) * target
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)
    fraction = position - lower

    return values[lower] + fraction * (values[upper] - values[lower])


def analyse(rates, invoice_eur, months, target):
    """Calibrate a buffer and evaluate it on out-of-sample observations."""
    training = []
    testing = []

    # Create hypothetical invoices with settlement dates months later.
    for i in range(len(rates) - months):
        start_date, start_rate = rates[i]
        end_date, end_rate = rates[i + months]

        initial_cost = invoice_eur / start_rate
        settlement_cost = invoice_eur / end_rate
        change = (settlement_cost - initial_cost) / initial_cost

        # Exclude periods which cross the training/testing boundary.
        if end_date < CUTOFF:
            training.append(change)
        elif start_date >= CUTOFF:
            testing.append((initial_cost, settlement_cost, change))

    if not training or not testing:
        raise ValueError("Not enough training or testing observations.")

    buffer = max(0, percentile_inc(training, target))
    covered = 0
    baseline_covered = 0
    extra_budget = 0
    shortfalls = []

    # Freeze the buffer and evaluate each test-period invoice.
    for initial_cost, settlement_cost, change in testing:
        budget = initial_cost * (1 + buffer)
        covered += settlement_cost <= budget
        baseline_covered += settlement_cost <= initial_cost
        extra_budget += budget - initial_cost
        shortfalls.append(max(0, settlement_cost - budget))

    count = len(testing)

    return {
        "invoice_eur": invoice_eur,
        "months": months,
        "target": target,
        "training": len(training),
        "testing": count,
        "buffer": buffer,
        "covered": covered,
        "coverage": covered / count,
        "baseline": baseline_covered / count,
        "average_reserve": extra_budget / count,
        "worst_change": max(obs[2] for obs in testing),
        "max_shortfall": max(shortfalls),
    }


def read_inputs():
    """Ask for valid scenario inputs."""
    while True:
        try:
            invoice = float(input("Invoice amount in EUR: "))
            months = int(input("Payment period in months (1-12): "))
            target = float(input("Target coverage (0-100%): ")) / 100

            if (
                math.isfinite(invoice) and invoice > 0
                and 1 <= months <= 12
                and 0 <= target <= 1
            ):
                return invoice, months, target

            print("Please enter values within the stated ranges.")

        except ValueError:
            print("Please enter numbers only.")


def print_result(result):
    """Display a single scenario's results."""
    print("\n--- Results ---")
    print(f"Training observations: {result['training']}")
    print(f"Testing observations: {result['testing']}")
    print(f"Contingency buffer: {result['buffer']:.2%}")
    print(f"Coverage with buffer: {result['coverage']:.2%}")
    print(f"Coverage without buffer: {result['baseline']:.2%}")
    print(f"Average extra budget: £{result['average_reserve']:,.2f}")
    print(f"Largest observed cost increase: {result['worst_change']:.2%}")
    print(f"Largest budget shortfall: £{result['max_shortfall']:,.2f}")


def compare_scenarios(rates):
    """Run preset sensitivity tests without repeated manual inputs."""
    scenarios = [
        (3, 0.50), (3, 0.75), (3, 0.90), (3, 0.95),
        (1, 0.90), (6, 0.90), (12, 0.90),
    ]

    print("\nSensitivity analysis: EUR 10,000 invoice")
    print(
        f"{'Months':>6} {'Target':>8} {'Buffer':>8} "
        f"{'Coverage':>9} {'Tests':>6} {'Reserve (£)':>13} {'Shortfall (£)':>14}"
    )
    print("-" * 72)

    for months, target in scenarios:
        result = analyse(rates, 10000, months, target)

        print(
            f"{months:>6} {target:>8.0%} {result['buffer']:>8.2%} "
            f"{result['coverage']:>9.2%} {result['testing']:>6} "
            f"{result['average_reserve']:>13,.2f} "
            f"{result['max_shortfall']:>14,.2f}"
        )


def main():
    try:
        rates = load_rates()

        print("GBP/EUR EXCHANGE-RATE RISK ANALYSIS")
        print(f"Loaded {len(rates)} monthly exchange rates.")
        print(f"Data range: {rates[0][0]} to {rates[-1][0]}")

        while True:
            print("\n1. Analyse a custom invoice")
            print("2. Compare preset scenarios")
            print("3. Exit")

            choice = input("Select an option: ").strip()

            if choice == "1":
                invoice, months, target = read_inputs()
                print_result(analyse(rates, invoice, months, target))
            elif choice == "2":
                compare_scenarios(rates)
            elif choice == "3":
                break
            else:
                print("Please select 1, 2 or 3.")

    except (OSError, ValueError, IndexError) as error:
        print(f"Unable to run the model: {error}")


if __name__ == "__main__":
    main()

