OPERATING SYSTEM ALGORITHMS

Files
- main.py: Python program for FCFS, Round Robin, and Banker's Algorithm.
- sample_input.txt: Example values entered through the menu.
- sample_output.txt: Corresponding scheduling results and Banker's Algorithm output.

Requirements
- Python 3
- No additional Python packages are needed.

How to run
1. Extract the ZIP file.
2. Open a terminal or command prompt in the extracted folder.
3. Run:

   python main.py

4. Select an option from the menu.

CPU Scheduling
- Select 1 for FCFS. Enter the number of processes, then the arrival time
  and burst time for each process.
- Select 2 for Round Robin. Enter the same process information, followed
  by a positive time quantum.
- The program displays a Gantt chart, each process's completion, waiting,
  and turnaround times, and the two averages.

Banker's Algorithm
- Select 3 to display the Banker's Algorithm result.
- The allocation, maximum, and available-resource values are included in
  the program. This option does not ask for matrix inputs, as requested
  in the activity submission instructions.
- The program calculates the Need Matrix and checks for a safe sequence.

Notes
- Arrival times must be zero or greater.
- Burst times and the time quantum must be greater than zero.
- FCFS is non-preemptive. Round Robin is preemptive.
