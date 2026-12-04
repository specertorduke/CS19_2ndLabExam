from collections import deque


def read_integer(prompt, minimum=None):
    """Read an integer and keep asking until the value is valid."""
    while True:
        try:
            value = int(input(prompt))
            if minimum is not None and value < minimum:
                print(f"Please enter a value greater than or equal to {minimum}.")
                continue
            return value
        except ValueError:
            print("Invalid input. Please enter a whole number.")


def get_processes():
    """Get the arrival and burst times of each process."""
    count = read_integer("Enter the number of processes: ", 1)
    processes = []

    for index in range(count):
        print(f"\nProcess P{index + 1}")
        arrival = read_integer("Arrival time: ", 0)
        burst = read_integer("Burst time: ", 1)
        processes.append({
            "id": index,
            "name": f"P{index + 1}",
            "arrival": arrival,
            "burst": burst
        })

    return processes


def print_gantt_chart(segments):
    """Display each execution interval as a Gantt chart."""
    if not segments:
        print("No processes to display.")
        return

    widths = []
    for name, start, end in segments:
        # Leave enough room for the process name and the time values.
        widths.append(max(5, len(name) + 2, len(str(start)) + 1, len(str(end)) + 1))

    border = "+" + "+".join("-" * width for width in widths) + "+"
    labels = "|" + "|".join(
        name.center(width) for (name, _, _), width in zip(segments, widths)
    ) + "|"

    # Print the time at the beginning and end of every interval.
    times = str(segments[0][1])
    for width, (_, _, end) in zip(widths, segments):
        times += " " * (width + 1 - len(str(end))) + str(end)

    print("\nGantt Chart:")
    print(border)
    print(labels)
    print(border)
    print(times)


def print_results(processes, completion_times, segments):
    """Calculate and display waiting and turnaround times."""
    print_gantt_chart(segments)

    total_waiting = 0
    total_turnaround = 0

    print("\nProcess  Arrival  Burst  Completion  Waiting  Turnaround")
    for process in processes:
        process_id = process["id"]
        turnaround = completion_times[process_id] - process["arrival"]
        waiting = turnaround - process["burst"]

        total_waiting += waiting
        total_turnaround += turnaround

        print(
            f"{process['name']:<8}"
            f"{process['arrival']:<9}"
            f"{process['burst']:<7}"
            f"{completion_times[process_id]:<12}"
            f"{waiting:<9}"
            f"{turnaround}"
        )

    count = len(processes)
    print(f"\nAverage Waiting Time: {total_waiting / count:.2f}")
    print(f"Average Turnaround Time: {total_turnaround / count:.2f}")


def fcfs_scheduling(processes):
    """Run First Come First Serve (non-preemptive) scheduling."""
    # FCFS handles processes in arrival order. The original order is used
    # when two processes have the same arrival time.
    ordered = sorted(processes, key=lambda process: (process["arrival"], process["id"]))
    current_time = 0
    completion_times = {}
    segments = []

    for process in ordered:
        if current_time < process["arrival"]:
            # CPU remains idle until the next process arrives.
            segments.append(("Idle", current_time, process["arrival"]))
            current_time = process["arrival"]

        start = current_time
        current_time += process["burst"]
        segments.append((process["name"], start, current_time))
        completion_times[process["id"]] = current_time

    print("\nFCFS Scheduling")
    print_results(processes, completion_times, segments)


def round_robin_scheduling(processes, quantum):
    """Run Round Robin (preemptive) scheduling using a ready queue."""
    ordered = sorted(processes, key=lambda process: (process["arrival"], process["id"]))
    remaining = {process["id"]: process["burst"] for process in processes}
    completion_times = {}
    ready_queue = deque()
    segments = []

    current_time = 0
    next_process = 0

    while len(completion_times) < len(processes):
        # Add every process that has arrived by the current time.
        while (next_process < len(ordered)
               and ordered[next_process]["arrival"] <= current_time):
            ready_queue.append(ordered[next_process]["id"])
            next_process += 1

        if not ready_queue:
            # If no process is ready, move the clock to the next arrival.
            next_arrival = ordered[next_process]["arrival"]
            if current_time < next_arrival:
                segments.append(("Idle", current_time, next_arrival))
                current_time = next_arrival
            continue

        process_id = ready_queue.popleft()
        process = processes[process_id]
        run_time = min(quantum, remaining[process_id])

        start = current_time
        current_time += run_time
        remaining[process_id] -= run_time
        segments.append((process["name"], start, current_time))

        # New arrivals enter the queue before the running process is added
        # again, if it still has some burst time left.
        while (next_process < len(ordered)
               and ordered[next_process]["arrival"] <= current_time):
            ready_queue.append(ordered[next_process]["id"])
            next_process += 1

        if remaining[process_id] > 0:
            ready_queue.append(process_id)
        else:
            completion_times[process_id] = current_time

    print("\nRound Robin Scheduling")
    print(f"Time Quantum: {quantum}")
    print_results(processes, completion_times, segments)


def bankers_algorithm():
    """Run the Banker's Algorithm using the example from the activity."""
    # These values are the standard example that produces the Need Matrix
    # and safe sequence shown in the activity screenshot.
    allocation = [
        [0, 1, 0],
        [2, 0, 0],
        [3, 0, 2],
        [2, 1, 1],
        [0, 0, 2]
    ]

    maximum = [
        [7, 5, 3],
        [3, 2, 2],
        [9, 0, 2],
        [2, 2, 2],
        [4, 3, 3]
    ]

    available = [3, 3, 2]
    process_count = len(allocation)
    resource_count = len(available)

    # Need is the number of additional resources each process may request.
    need = []
    for process_id in range(process_count):
        row = []
        for resource_id in range(resource_count):
            row.append(maximum[process_id][resource_id] - allocation[process_id][resource_id])
        need.append(row)

    work = available[:]
    finished = [False] * process_count
    safe_sequence = []

    # Find a process whose remaining need can be met by the available work.
    while len(safe_sequence) < process_count:
        found_process = False

        for process_id in range(process_count):
            if finished[process_id]:
                continue

            can_finish = all(
                need[process_id][resource_id] <= work[resource_id]
                for resource_id in range(resource_count)
            )

            if can_finish:
                # Once it finishes, the process releases its allocated resources.
                for resource_id in range(resource_count):
                    work[resource_id] += allocation[process_id][resource_id]

                finished[process_id] = True
                safe_sequence.append(f"P{process_id}")
                found_process = True

        if not found_process:
            break

    print("\nBanker's Algorithm")
    print("Need Matrix:")
    for process_id, row in enumerate(need):
        print(f"P{process_id}: {row}")

    if all(finished):
        print("\nSystem is in a Safe State.")
        print("Safe Sequence: " + " -> ".join(safe_sequence))
    else:
        print("\nSystem is in an Unsafe State.")
        print("No safe sequence exists.")


def main():
    while True:
        print("\nOperating System Algorithms")
        print("1. First Come First Serve (FCFS)")
        print("2. Round Robin")
        print("3. Banker's Algorithm")
        print("4. Exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            processes = get_processes()
            fcfs_scheduling(processes)
        elif choice == "2":
            processes = get_processes()
            quantum = read_integer("Enter the time quantum: ", 1)
            round_robin_scheduling(processes, quantum)
        elif choice == "3":
            bankers_algorithm()
        elif choice == "4":
            print("Program ended.")
            break
        else:
            print("Invalid choice. Please select 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
