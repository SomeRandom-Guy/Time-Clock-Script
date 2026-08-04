
'''
This is a simple program to digitally allow employees to "punch" in and out for their shifts.
The program will run continuously, waiting for employee input. Only terminating when the user chooses to exit.
the employee enters their ID to clock in or out. and the ID is verified against a file containing the valid IDs.
Once the ID is verified, the program will log the date and time of the clock in or out event. 
The logged information will include the employee's ID, employee name, the date, and the time of the event.
the logged information will be stored in a log file that will be referenced at the end of the week/month.

The ID list will contain the list of valid employee IDs, and the employee names.

~Future Plans~
- Add a feature to allow employees to view their shift history.
- Implement an SQL Database instead of text files to allow for more efficient data management.
- implement a more robust authentication system.
- implement a GUI for end users to access time sheet and employee information.
- have the program run through a web interface instead of command line.
- implement a automatic employee file system that pulls employee data from a central database.
- implement encryption on the log file.
- implement system to hide user input since IDs are used for authentication.
- 

'''

from datetime import datetime
from getpass import getpass
import sys
import termios
import tty

#write to log accepts any string
def write_to_log(msg):
    with open("log.txt", "a") as f:
        f.write(msg + "\n")

#if input is given, set current date to inputted date by converting input into a datetime object
def date_set(current_date, input=None):
    if input is None:
            if current_date.day != datetime.now().day:
                current_date = datetime.now()
                print(f"Date changed to: {current_date.strftime("%m-%d-%Y")}")
                write_to_log(f"Date changed to: {current_date.strftime("%m-%d-%Y")}")
    else:
        current_date = datetime.strptime(input, "%m-%d-%Y")
        print(f"Date changed to: {current_date.strftime("%m-%d-%Y")}")
        write_to_log(f"Date changed to: {current_date.strftime("%m-%d-%Y")}")

def read_hidden_id(first_digit):
    chars = [first_digit]

    while True:
        ch = getch()

        if ch in ("\r", "\n"):
            print()  # Move to the next line
            return "".join(chars)

        elif ch == "\x7f":  # Backspace
            if chars:
                chars.pop()

        elif ch.isdigit():
            chars.append(ch)


def getch():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch

def main():

    current_date = datetime.now()

    write_to_log(f"Program launched on: {current_date.strftime("%m-%d-%Y %I:%M:%S %p")}")

    while True: #program will run continuously until the user chooses to exit via 'q' or 'quit'

        #when the day changes, mark the new day
        date_set(current_date)
        print("Swipe card or enter ID manually (press 'q' to quit): ", end="", flush=True)
        #input_msg = getpass("Swipe card or enter ID manually (press 'q' to quit): ")
        ch = getch()

        if ch.isalpha():
            print(ch)
            if ch == 'q':
                print("Exiting program.")
                exit()
            elif ch == 'h':
                print("Help information goes here.")
        if ch.isdigit():
            # Dont echo digits
            input_msg = read_hidden_id(ch)

            try:
                # Sanitize input
                if input_msg.isdigit() and int(input_msg) > 0 and len(input_msg) == 10: # Check if the input is a valid integer, greater than 0 and 10 digits
                    input_msg = int(input_msg)
                    # Check if the input ID is in the list of valid IDs
                    # The ID file has the format of "ID firstname lastname"
                    with open("ids.txt", "r") as f:
                        file_ids = [line.strip() for line in f] 
                        ids = [line.split()[0] for line in file_ids]
                        names = [line.split()[1] + " " + line.split()[2] for line in file_ids]
                        status = [line.split()[3] for line in file_ids]

                    if str(input_msg) in ids:
                        # Get the corresponding info for the ID, then log the event in the format: ID, Name, Date, Time (12-hour format), Status
                        status_temp = status[ids.index(str(input_msg))]
                        current_time = datetime.now().strftime("%m-%d-%Y %I:%M:%S %p")
                        name = names[ids.index(str(input_msg))]

                        # update status of employee that just punched in (C = Clock in, L = Clock out)
                        if status_temp == "IN":
                            status_temp = "OUT"
                        else:
                            status_temp = "IN"

                        # update the user changing the message based on employee status
                        if status_temp == "IN":
                            print(f"Punch Accepted - {name} has clocked in.")
                        else:
                            print(f"Punch Accepted - {name} has clocked out.")

                        #update the status in the status list
                        status[ids.index(str(input_msg))] = status_temp

                        # Write employee data back to the file
                        with open("ids.txt", "w") as f:
                            for i, id in enumerate(ids):
                                f.write(f"{id} {names[i]} {status[i]}\n")

                        # Write the log entry to the log file, changing the status value to a readable string format
                        status_text = "Clocked in" if status_temp == "IN" else "Clocked out"
                        write_to_log(f"Time Punch: ID: {input_msg}, Name: {name}, Time: {current_time}, Status: {status_text}")
                        
                    else:
                        print("Invalid Employee ID, please try again.")
            except Exception as e:
                    print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()