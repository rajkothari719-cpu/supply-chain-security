# -------------------------------------------------------------
# Unit 1- Regulatory Compliance Engine 
# Discrete Mathematics-C.P.
#-------------------------------------------------------------- 
import mysql.connector 
def database_connection(): 
    try: 
        connection=mysql.connector.connect(
            host="localhost", 
            user="root", 
            password="123456",
            database="Supply-Chain" 
        )  
        print("Database Connection Successful") 
        return connection
    except mysql.connector.Error as error: 
        print("SQL Connection Error: ",error) 
        return None  
def get_shipments(connection): 
    cursor=connection.cursor(dictionary=True) 
    cursor.execute("SELECT * FROM Shipments") 
    data=cursor.fetchall() 
    cursor.close() 
    return data 
def create_knowledge_base(shipment): 
    knowledge_base=[] 
    if shipment["certified"]==1: 
        knowledge_base.append({"C"}) 
    else: 
        knowledge_base.append({"~C"}) 
    if shipment["inspection"]==1: 
        knowledge_base.append({"I"}) 
    else: 
        knowledge_base.append({"~I"})   
    knowledge_base.append({"~C","~I","L"}) 
    return knowledge_base
#Negate(Opposite Assumption) 
def negate(literal): 
    if literal.startswith("~"): 
        return literal[1:] 
    else: 
        return "~"+literal  
#Resolving 2 Clauses 
def resolve(clause1,clause2): 
    resolvents=[] 

    for literal in clause1: 
        opposite=negate(literal) 
        if(opposite in clause2): 
            new_clause=((clause1-{literal})|(clause2-{opposite}))  
            resolvents.append(new_clause) 
    return resolvents  
#Resolution Refutation 
def resolution_refutation(knowledge_base,target): 

    clauses=set(frozenset(clauses) for clauses in knowledge_base) 
    negated_goal=negate(target) 

    clauses.add(frozenset([negated_goal])) 

    while True: 
        new_clauses=set() 
        clauses_list=list(clauses)  
        for i in range(len(clauses_list)): 
            for j in range(i+1,len(clauses_list)): 
                resol=resolve(set(clauses_list[i]),set(clauses_list[j])) 
                for r in resol: 
                    if len(r)==0: 
                        return "Proven"  
                    frozen_r=frozenset(r) 
                    if frozen_r not in clauses: 
                        new_clauses.add(frozen_r) 
        if not new_clauses: 
            return "Not Proven" 
        clauses.update(new_clauses) 

def check_compliant(knowledge_base): 
    compliant_result=resolution_refutation(knowledge_base,"L") 
    if(compliant_result=="Proven"): 
        return "compliant"
    noncompliant_result=resolution_refutation(knowledge_base,"~L") 
    if(noncompliant_result=="Proven"): 
        return "Not compliant" 
    return "Undefined" 

def main(): 
    connection=database_connection 
    if connection is None: 
        print("No connection found") 
        return 
    shipments=get_shipments(connection) 
    for shipment in shipments: 
        knowledge_base=create_knowledge_base(shipment) 
        result=check_compliant(knowledge_base) 
        print("Shipment: ",shipment["shipment_id"]) 
        print("Result",result)  
    connection.close() 
if __name__ == "__main__": 
    main()

    