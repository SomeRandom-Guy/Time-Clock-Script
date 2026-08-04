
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
current_date = datetime.now()
print(current_date)

#write to log accepts any string
def write_to_log(msg):
    with open("log.txt", "a") as f:
        f.write(msg + "\n")

#function to change the date
def date_set():
    if current_date.day != datetime.now().day:
            current_date = datetime.now()
            print(f"Date changed to: {current_date}")
    #return f"Program launched on: {current_date}"

def main():

    # when program is launched, mark the date
    #launch_date = datetime.now().strftime("%m-%d-%Y")
    #today_date = launch_date
    
    write_to_log(f"Program launched on: {current_date}")

    while True: #program will run continuously until the user chooses to exit via 'q' or 'quit'

        #when the date changes, mark the new date, but only if it's a new day so as to not constantly print the date.
        date_set()
        
        input_id = input("Enter the ID from the card (press 'q' to quit): ")

        # Sanitize input
        if input_id.isdigit(): # Check if the input is a valid integer
            input_id = int(input_id)
            # Check if the input ID is in the list of valid IDs
            # The ID file has the format of "ID firstname lastname"
            with open("ids.txt", "r") as f:
                file_ids = [line.strip() for line in f] 
                ids = [line.split()[0] for line in file_ids]
                names = [line.split()[1] + " " + line.split()[2] for line in file_ids]
    
            if str(input_id) in ids:
                # Get the corresponding name for the ID, then log the event in the format: ID, Name, Date, Time (12-hour format)

                current_time = datetime.now().strftime("%m-%d-%Y %I:%M:%S %p")
                name = names[ids.index(str(input_id))]

                # Log the event
                print("Punch Accepted")
                write_to_log(f"Time Punch: ID: {input_id}, Name: {name}, Time: {current_time}")
    
            else:
                print("Invalid Employee ID, please try again.")
            
        elif (input_id == "q" or input_id == 'quit'):
            print("Quitting the program.")
            exit()
        else: # If the input is not a valid ID and not a quit command, reset the input
            print("Invalid input. Please enter a valid ID or 'q' to quit.")

if __name__ == "__main__":
    main()