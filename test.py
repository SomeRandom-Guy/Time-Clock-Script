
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
- Implement a Database instead of text files to allow for more efficient data management.
- implement a more robust authentication system.
- implement a GUI for end users to access time sheet and employee information.
- have the program run through a web interface instead of command line.
- implement a automatic employee file system that pulls employee data from a central d
- implement encryption on the log file.

'''

from datetime import datetime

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

def main():

    current_date = datetime.now()

    # when program is launched, mark the date
    #launch_date = datetime.now().strftime("%m-%d-%Y")
    #today_date = launch_date
    
    write_to_log(f"Program launched on: {current_date.strftime("%m-%d-%Y %I:%M:%S %p")}")

    while True: #program will run continuously until the user chooses to exit via 'q' or 'quit'

        #when the day changes, mark the new day
        date_set(current_date)
        
        input_msg = input("Enter the ID from the card (press 'q' to quit): ")
        if input_msg:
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
                        # Get the corresponding name for the ID, then log the event in the format: ID, Name, Date, Time (12-hour format), Status
                        # Get the corresponding status for the ID
                        status_temp = status[ids.index(str(input_msg))]
                        current_time = datetime.now().strftime("%m-%d-%Y %I:%M:%S %p")
                        name = names[ids.index(str(input_msg))]

                        # update status of employee that just punched in (C = Clock in, L = Clock out)
                        if status_temp == "C":
                            status_temp = "L"
                        else:
                            status_temp = "C"

                        # update the user changing the message based on employee status
                        if status_temp == "C":
                            print(f"Punch Accepted - {name} has clocked in.")
                        else:
                            print(f"Punch Accepted - {name} has clocked out.")
                            
                        #update the status in the status list
                        status[ids.index(str(input_msg))] = status_temp
                        # Write the updated status back to the file, not overwriting the entire file and maintaining the existing order and status for other employees
                        with open("ids.txt", "w") as f:
                            for i, id in enumerate(ids):
                                f.write(f"{id} {names[i]} {status[i]}\n")

                        # Write the log entry to the log file, changing the status value to a readable string format
                        # Write the log entry to the log file, changing the status value to a readable string format
                        status_text = "Clocked in" if status_temp == "C" else "Clocked out"
                        write_to_log(f"Time Punch: ID: {input_msg}, Name: {name}, Time: {current_time}, Status: {status_text}")
                        
                    else:
                        print("Invalid Employee ID, please try again.")
                elif str(input_msg).lower() == "time":
                    input_msg = input("Enter the time you wish to change the system to: ")
                    if input_msg: # Make sure that the input time is a valid format
                        try:
                            datetime.strptime(input_msg, "%m-%d-%Y")
                        except ValueError:
                            print("Invalid date format. Please use MM-DD-YYYY.")
                            continue
                        date_set(current_date, input_msg)
                        current_date = datetime.strptime(input_msg, "%m-%d-%Y")
                elif (input_msg == "q" or input_msg == 'quit'):
                    print("Quitting the program.")
                    write_to_log(f"Program quit on: {current_date.strftime("%m-%d-%Y %I:%M:%S %p")}")
                    exit()
                else: # If the input is not a valid ID and not a quit command, reset the input
                    print("Invalid input. Please enter a valid ID or 'q' to quit.")
            except Exception as e:
                print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()