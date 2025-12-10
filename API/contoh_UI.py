import tkinter as tk
from tkinter import ttk
import requests
import json

def create_tkinter_ui():
    # Main window setup
    root = tk.Tk()
    root.title("eNose Meat API Client")

    # Input fields dictionary to hold Entry widgets
    input_entries = {}
    # Define the ordered list of input labels
    input_labels = ['MQ135', 'MQ136', 'MQ2', 'MQ3', 'MQ4', 'MQ5', 'MQ6', 'MQ8', 'MQ9', 'Temperature']
    default_values = {key: 0.0 for key in input_labels}
    default_values['Temperature'] = 25.0

    # Create labels and entry widgets
    for i, label_text in enumerate(input_labels):
        ttk.Label(root, text=f"{label_text}:").grid(row=i, column=0, padx=5, pady=2, sticky='w')
        entry = ttk.Entry(root)
        entry.insert(0, str(default_values[label_text])) # Set default value
        entry.grid(row=i, column=1, padx=5, pady=2, sticky='ew')
        input_entries[label_text] = entry

    # Output area for API response
    response_label = ttk.Label(root, text="API Response:")
    response_label.grid(row=len(input_labels), column=0, columnspan=2, padx=5, pady=5, sticky='w')

    response_text_widget = tk.Text(root, height=10, width=50, wrap='word')
    response_text_widget.grid(row=len(input_labels) + 1, column=0, columnspan=2, padx=5, pady=2, sticky='nsew')
    response_text_widget.config(state=tk.DISABLED) # Make it read-only

    # Function to send data to API
    def send_data():
        x_new_list = []
        # Collect input values in the specified order
        for label_text in input_labels:
            entry_widget = input_entries[label_text]
            try:
                x_new_list.append(float(entry_widget.get()))
            except ValueError:
                response_text_widget.config(state=tk.NORMAL)
                response_text_widget.delete(1.0, tk.END)
                response_text_widget.insert(tk.END, f"Error: Invalid input for {label_text}. Please enter a number.")
                response_text_widget.config(state=tk.DISABLED)
                return

        # Construct the JSON payload exactly as requested: {'data': [[...values...]]}
        payload = {"data": [x_new_list]}
        input_json = json.dumps(payload)
        
        api_url = "http://localhost:8080/enose_meat"
        headers = {'Content-Type':'application/json'}

        response_text_widget.config(state=tk.NORMAL)
        response_text_widget.delete(1.0, tk.END)
        response_text_widget.insert(tk.END, f"Sending data: {input_json}\n")
        response_text_widget.config(state=tk.DISABLED)

        try:
            predictions = requests.post(api_url, data=input_json, headers=headers)
            
            if predictions.ok:
                hasil = predictions.json()
                
                # Assuming 'hasil' is a dictionary or list, format for display
                formatted_hasil = json.dumps(hasil, indent=2)

                # Parse the JSON string
                data = json.loads(formatted_hasil)

                # Access the nested dictionary (assuming the key '0' always exists for this structure)
                nested_data = data.get('0', {})

                # Extract 'class' and 'TVC' values
                class_value = nested_data.get('class')
                tvc_value = nested_data.get('TVC')
                
                display_output = f"API Response Status Code: {predictions.status_code}\n" \
                                 f"Class: {class_value}\n" \
                                 f"TVC: {tvc_value}"
                # Note: pd.DataFrame and to_excel are not directly applicable for display in a Tkinter Text widget.
            else:
                display_output = f"gagal\nAPI Response Status Code: {predictions.status_code}\nError: {predictions.text}"

        except requests.exceptions.ConnectionError as e:
            display_output = f"Connection Error: Could not connect to the API server.\nPlease ensure the server is running at {api_url}. Error: {e}"
        except requests.exceptions.RequestException as e:
            display_output = f"Request Error: An unexpected error occurred while communicating with the API. Error: {e}"
        except Exception as e:
            display_output = f"An unexpected error occurred: {e}"

        response_text_widget.config(state=tk.NORMAL)
        response_text_widget.insert(tk.END, display_output)
        response_text_widget.config(state=tk.DISABLED)

    # Submit button
    submit_button = ttk.Button(root, text="Submit Data", command=send_data)
    submit_button.grid(row=len(input_labels) + 2, column=0, columnspan=2, padx=5, pady=10)

    # Configure column and row weights for resizing
    root.grid_columnconfigure(1, weight=1)
    root.grid_rowconfigure(len(input_labels) + 1, weight=1) # Allow response_text_widget to expand

    # Start the Tkinter event loop
    root.mainloop()

# Call the function to create and run the UI
# WARNING: Tkinter UI will not be interactive in standard Colab output.
# You might need to run this script in a local Python environment for visual interaction.
print("Attempting to create Tkinter UI. Please note: Tkinter UI is not typically interactive in Colab output.")
print("You may need to run this script in a local Python environment to see the UI.")
create_tkinter_ui()
