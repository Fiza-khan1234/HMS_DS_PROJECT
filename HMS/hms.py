"""
HOSPITAL MANAGEMENT SYSTEM (HMS)
Data Structures Project
Fiza Khan (BSE-25F-647)
Sheikh Muhammad Saad(BSE-25F-642)
Muhammad Hafeez(BSE-23F-209)

Concepts used (all written from scratch):
    1. Array         -> stores patient records, always sorted by patient ID
    2. Binary Search -> finds a patient in the sorted array by ID
    3. Queue         -> waiting list, first come first served
    4. Stack         -> undo the last action, and visit history of a patient

Run:  python hms.py
"""

MAX_PATIENTS = 100


# ============================================================
# 1. ARRAY  (patient records, fixed size, sorted by ID)
# ============================================================
class PatientArray:
    def __init__(self, capacity):
        self.capacity = capacity
        self.data = [None] * capacity      # fixed number of places
        self.count = 0                     # how many places are used

    def is_full(self):
        return self.count == self.capacity

    def insert(self, patient):
        """
        Shift larger IDs one place to the right, then put the new
        patient in the gap. The array stays sorted. O(n)
        """
        i = self.count - 1
        while i >= 0 and self.data[i].patient_id > patient.patient_id:
            self.data[i + 1] = self.data[i]
            i -= 1
        self.data[i + 1] = patient
        self.count += 1

    def delete(self, index):
        """Shift everything after the index one place to the left. O(n)"""
        for i in range(index, self.count - 1):
            self.data[i] = self.data[i + 1]
        self.data[self.count - 1] = None
        self.count -= 1


# ============================================================
# 2. BINARY SEARCH  (works because the array is sorted)
# ============================================================
def binary_search(array, patient_id):
    """
    Look at the middle patient. If the ID is larger, search only the
    right half. If it is smaller, search only the left half. O(log n)
    Returns the index, or -1 if the ID is not there.
    """
    low = 0
    high = array.count - 1
    while low <= high:
        mid = (low + high) // 2
        mid_id = array.data[mid].patient_id
        if mid_id == patient_id:
            return mid
        if mid_id < patient_id:
            low = mid + 1
        else:
            high = mid - 1
    return -1


# ============================================================
# 3. QUEUE  (waiting list, First In First Out)
# ============================================================
class Queue:
    """
    Circular queue. After the last place it goes back to place 0,
    so the places left empty at the front are used again.
    """

    def __init__(self, capacity):
        self.capacity = capacity
        self.data = [None] * capacity
        self.front = 0
        self.count = 0

    def is_empty(self):
        return self.count == 0

    def is_full(self):
        return self.count == self.capacity

    def enqueue(self, patient):
        """Add at the rear. O(1)"""
        if self.is_full():
            return False
        rear = (self.front + self.count) % self.capacity
        self.data[rear] = patient
        self.count += 1
        return True

    def dequeue(self):
        """Remove from the front. O(1)"""
        if self.is_empty():
            return None
        patient = self.data[self.front]
        self.data[self.front] = None
        self.front = (self.front + 1) % self.capacity
        self.count -= 1
        return patient

    def peek(self):
        """See the front patient without removing them. O(1)"""
        if self.is_empty():
            return None
        return self.data[self.front]

    def to_list(self):
        """All patients from front to rear. O(n)"""
        result = []
        for i in range(self.count):
            result.append(self.data[(self.front + i) % self.capacity])
        return result

    # The next two are only used by undo.
    def undo_enqueue(self):
        """Take back the patient who was added last."""
        self.count -= 1
        rear = (self.front + self.count) % self.capacity
        self.data[rear] = None

    def undo_dequeue(self, patient):
        """Put a patient back at the front."""
        self.front = (self.front - 1) % self.capacity
        self.data[self.front] = patient
        self.count += 1


# ============================================================
# 4. STACK  (undo and visit history, Last In First Out)
# ============================================================
class Stack:
    def __init__(self):
        self.data = []

    def is_empty(self):
        return len(self.data) == 0

    def push(self, item):
        """Put an item on the top. O(1)"""
        self.data.append(item)

    def pop(self):
        """Take the top item off. O(1)"""
        if self.is_empty():
            return None
        return self.data.pop()

    def size(self):
        return len(self.data)

    def to_list(self):
        """All items from top to bottom, newest first. O(n)"""
        result = []
        for i in range(len(self.data) - 1, -1, -1):
            result.append(self.data[i])
        return result


# ============================================================
# PATIENT AND HOSPITAL  (uses the four concepts)
# ============================================================
class Patient:
    def __init__(self, patient_id, name, age, disease):
        self.patient_id = patient_id
        self.name = name
        self.age = age
        self.disease = disease
        self.visits = Stack()


class Hospital:
    """Every action returns a message, so the menu only has to print it."""

    def __init__(self, capacity=MAX_PATIENTS):
        self.records = PatientArray(capacity)
        self.waiting = Queue(capacity)
        self.undo_stack = Stack()

    def find(self, patient_id):
        index = binary_search(self.records, patient_id)
        if index == -1:
            return None
        return self.records.data[index]

    def is_waiting(self, patient):
        return patient in self.waiting.to_list()

    def register(self, patient_id, name, age, disease):
        if self.records.is_full():
            return "Hospital records are full."
        if self.find(patient_id) is not None:
            return f"Patient ID {patient_id} already exists."
        patient = Patient(patient_id, name, age, disease)
        self.records.insert(patient)
        self.undo_stack.push(("register", patient))
        return f"{name} registered with ID {patient_id}."

    def delete(self, patient_id):
        index = binary_search(self.records, patient_id)
        if index == -1:
            return "Patient not found."
        patient = self.records.data[index]
        if self.is_waiting(patient):
            return f"{patient.name} is in the waiting list. Treat them first."
        self.records.delete(index)
        self.undo_stack.push(("delete", patient))
        return f"{patient.name} deleted."

    def add_to_waiting(self, patient_id):
        patient = self.find(patient_id)
        if patient is None:
            return "Patient not found. Register them first."
        if self.is_waiting(patient):
            return f"{patient.name} is already waiting."
        if not self.waiting.enqueue(patient):
            return "Waiting list is full."
        self.undo_stack.push(("wait", patient))
        return f"{patient.name} added to waiting list. Number: {self.waiting.count}"

    def treat_next(self, note):
        patient = self.waiting.dequeue()
        if patient is None:
            return "No patient is waiting."
        patient.visits.push(note)
        self.undo_stack.push(("treat", patient))
        return f"{patient.name} treated. Visit saved in history."

    def undo(self):
        action = self.undo_stack.pop()
        if action is None:
            return "Nothing to undo."
        kind, patient = action
        if kind == "register":
            self.records.delete(binary_search(self.records, patient.patient_id))
            return f"Undone: registration of {patient.name}."
        if kind == "delete":
            self.records.insert(patient)
            return f"Undone: {patient.name} is restored."
        if kind == "wait":
            self.waiting.undo_enqueue()
            return f"Undone: {patient.name} removed from waiting list."
        # kind == "treat"
        patient.visits.pop()
        self.waiting.undo_dequeue(patient)
        return f"Undone: {patient.name} is back in the waiting list."


# ============================================================
# MENU
# ============================================================
def ask_text(message):
    while True:
        text = input(message).strip()
        if text:
            return text
        print("  This cannot be empty.")


def ask_number(message, low, high):
    while True:
        try:
            number = int(input(message))
        except ValueError:
            print("  Please enter a whole number.")
            continue
        if low <= number <= high:
            return number
        print(f"  Enter a number from {low} to {high}.")


def ask_id():
    return ask_number("Patient ID: ", 1, 999999)


def show_all(hospital):
    if hospital.records.count == 0:
        print("No patients registered.")
        return
    print(f"{'ID':<8}{'Name':<20}{'Age':<6}{'Disease':<20}{'Visits'}")
    print("-" * 60)
    for i in range(hospital.records.count):
        p = hospital.records.data[i]
        print(f"{p.patient_id:<8}{p.name:<20}{p.age:<6}{p.disease:<20}{p.visits.size()}")


def show_patient(hospital):
    patient = hospital.find(ask_id())
    if patient is None:
        print("Patient not found.")
        return
    print(f"\nName    : {patient.name}")
    print(f"Age     : {patient.age}")
    print(f"Disease : {patient.disease}")
    print("Visits  : (newest first)")
    if patient.visits.is_empty():
        print("  No visits yet.")
    for number, note in enumerate(patient.visits.to_list(), start=1):
        print(f"  {number}. {note}")


def show_waiting(hospital):
    if hospital.waiting.is_empty():
        print("No patient is waiting.")
        return
    for place, patient in enumerate(hospital.waiting.to_list(), start=1):
        print(f"{place}. {patient.name} (ID {patient.patient_id}) - {patient.disease}")


def load_sample_data(hospital):
    samples = [
        (50, "Ali Khan", 45, "Heart Pain"),
        (30, "Sara Ahmed", 29, "Fever"),
        (70, "Bilal Hussain", 52, "Fracture"),
        (20, "Ayesha Noor", 34, "Migraine"),
        (40, "Usman Tariq", 61, "Asthma"),
        (60, "Hina Malik", 23, "Allergy"),
    ]
    for row in samples:
        hospital.register(*row)
    hospital.add_to_waiting(30)
    hospital.add_to_waiting(70)
    hospital.add_to_waiting(50)
    hospital.undo_stack = Stack()      # sample data should not be undoable


MENU = """
============= HOSPITAL MANAGEMENT SYSTEM =============
 1. Register patient
 2. Search patient and visit history
 3. Show all patients
 4. Delete patient
 5. Add to waiting list
 6. Show waiting list
 7. Treat next patient
 8. Undo last action
 0. Exit
======================================================"""


def main():
    hospital = Hospital()
    load_sample_data(hospital)
    print("6 sample patients loaded.")

    while True:
        print(MENU)
        choice = input("Enter choice: ").strip()
        print()

        if choice == "1":
            patient_id = ask_id()
            name = ask_text("Name: ")
            age = ask_number("Age: ", 0, 130)
            disease = ask_text("Disease: ")
            print(hospital.register(patient_id, name, age, disease))
        elif choice == "2":
            show_patient(hospital)
        elif choice == "3":
            show_all(hospital)
        elif choice == "4":
            print(hospital.delete(ask_id()))
        elif choice == "5":
            print(hospital.add_to_waiting(ask_id()))
        elif choice == "6":
            show_waiting(hospital)
        elif choice == "7":
            patient = hospital.waiting.peek()
            if patient is None:
                print("No patient is waiting.")
            else:
                print(f"Now treating: {patient.name} ({patient.disease})")
                print(hospital.treat_next(ask_text("Doctor's note: ")))
        elif choice == "8":
            print(hospital.undo())
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Enter a number from 0 to 8.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram closed.")
