# -------------------------------------------------------------
# Genetic Evolution Engine 
# Discrete Mathematics-C.P.
#--------------------------------------------------------------  

import random


# -----------------------------------------
# 1. SECURITY METHODS
# -----------------------------------------

SECURITY_METHODS = [
    "QR Code Verification",
    "Digital Signature Verification",
    "Certificate Validation",
    "Supplier Authentication",
    "GPS Location Tracking",
    "Route Verification",
    "Weight Verification",
    "Temperature Monitoring",
    "Tamper-Proof Seal Verification",
    "Batch Number Verification",
    "RFID Authentication",
    "Invoice and Document Verification"
]

TOTAL_METHODS = len(SECURITY_METHODS)
SELECTED_METHODS = 6


# -----------------------------------------
# 2. CREATE CHROMOSOME
# -----------------------------------------

def create_chromosome(selected_methods):

    chromosome = []

    for method in SECURITY_METHODS:

        if method in selected_methods:
            chromosome.append(1)
        else:
            chromosome.append(0)

    return chromosome


# -----------------------------------------
# 3. DISPLAY CONFIGURATION
# -----------------------------------------

def display_configuration(name, chromosome):

    print("\n" + "=" * 55)
    print(name)
    print("=" * 55)

    print("\nBinary Representation:")

    for i in range(TOTAL_METHODS):
        print(f"{chromosome[i]}", end=" ")

    print("\n\nSelected Security Methods:")

    for i in range(TOTAL_METHODS):

        if chromosome[i] == 1:
            print(f"{i + 1}. {SECURITY_METHODS[i]}")

    print("\nTotal Selected Methods:", sum(chromosome))


# -----------------------------------------
# 4. REPAIR CHROMOSOME
# -----------------------------------------

def repair_chromosome(chromosome):

    selected = [
        i for i in range(TOTAL_METHODS)
        if chromosome[i] == 1
    ]

    unselected = [
        i for i in range(TOTAL_METHODS)
        if chromosome[i] == 0
    ]

    while len(selected) > SELECTED_METHODS:

        index = random.choice(selected)

        chromosome[index] = 0
        selected.remove(index)
        unselected.append(index)

    while len(selected) < SELECTED_METHODS:

        index = random.choice(unselected)

        chromosome[index] = 1
        unselected.remove(index)
        selected.append(index)

    return chromosome


# -----------------------------------------
# 5. CROSSOVER
# -----------------------------------------

def crossover(parent_a, parent_b):

    crossover_point = random.randint(
        1, TOTAL_METHODS - 1
    )

    print("\nCrossover Point:", crossover_point)

    print("\nParent A Binary:")
    print(parent_a)

    print("\nParent B Binary:")
    print(parent_b)

    child = (
        parent_a[:crossover_point]
        + parent_b[crossover_point:]
    )

    print("\nChild Before Repair:")
    print(child)

    child = repair_chromosome(child)

    print("\nChild After Repair:")
    print(child)

    return child


# -----------------------------------------
# 6. MUTATION
# -----------------------------------------

def mutation(chromosome, mutation_rate=1.0):

    print("\nMutation Process Started")

    if random.random() < mutation_rate:

        selected = [
            i for i in range(TOTAL_METHODS)
            if chromosome[i] == 1
        ]

        unselected = [
            i for i in range(TOTAL_METHODS)
            if chromosome[i] == 0
        ]

        method_to_remove = random.choice(selected)
        method_to_add = random.choice(unselected)

        chromosome[method_to_remove] = 0
        chromosome[method_to_add] = 1

        print("Method Removed:", SECURITY_METHODS[method_to_remove])
        print("Method Added:", SECURITY_METHODS[method_to_add])

    return chromosome


# -----------------------------------------
# 7. MAIN FUNCTION
# -----------------------------------------

def main():

    # Parent A contains the first six methods
    parent_a_methods = SECURITY_METHODS[:6]

    # Parent B contains the remaining six methods
    parent_b_methods = SECURITY_METHODS[6:]

    # Convert methods into binary chromosomes
    parent_a = create_chromosome(parent_a_methods)
    parent_b = create_chromosome(parent_b_methods)

    # Display Parent A and Parent B
    display_configuration("PARENT A", parent_a)
    display_configuration("PARENT B", parent_b)

    # Perform crossover
    child = crossover(parent_a, parent_b)

    # Display crossover result with binary and methods
    display_configuration("AFTER CROSSOVER", child)

    # Perform mutation
    mutated_child = mutation(child)

    # Display only actual selected methods after mutation
    print("\n" + "=" * 55)
    print("FINAL MUTATED SECURITY CONFIGURATION")
    print("=" * 55)

    for i in range(TOTAL_METHODS):

        if mutated_child[i] == 1:
            print(f"{i + 1}. {SECURITY_METHODS[i]}")

    print("\nTotal Selected Methods:", sum(mutated_child))


# -----------------------------------------
# 8. PROGRAM EXECUTION
# -----------------------------------------

if __name__ == "__main__":
    main()
