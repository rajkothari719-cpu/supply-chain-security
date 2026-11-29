#-------------------------------------------------------  
#Unit 3-Counting Algortihm 
#Discrete Mathematics-C.P.
#------------------------------------------------------- 
import mysql.connector 
import string 
import itertools 

#Factorial Function
def factorial(n): 
    if n==1 or n==0: 
        return 1 
    else: 
        return n*factorial(n-1)  
#Combination Function 
def combination(n,r): 
    return (factorial(n)//(factorial(r)*factorial(n-r))) 
#Permutation Function 
def permutation(n,r): 
    return (factorial(n)//factorial(n-r)) 
#Database Connection 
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
#Function to retrieve database tables 
def get_tables(connection): 
    cursor=connection.cursor() 
    cursor.execute("SHOW TABLES") 
    tables=[r[0].lower for r in cursor.fetchall()] 
    cursor.close() 
    return tables 
#Function to retrieve table's columns 
def get_columns(connection,table): 
    cursor=connection.cursor() 
    cursor.execute("Describe `"+table+"`") 
    columns=[c[0].lower for c in cursor.fetchall()] 
    cursor.close() 
    return columns 
#Function to segregate data based on the subunits 
def get_data(columns): 
    column_set=set(columns) 
    frieght_columns={'freight_ids','Cost','Distance','Weight'} 
    batch_columns={'Batch_ID'} 
    if frieght_columns.issubset(column_set): 
        return 'freight' 
    else: 
        return 'unknown' 
#Function to fetch data from the table 
def fetch_data_table(connection,table): 
    cursor=connection.cursor(dictionary=True) 
    cursor.execute("SELECT * FROM `"+table+"`") 
    data=cursor.fetchall() 
    cursor.close() 
    return data  
#Function to calculate the freight score 
def freight_score(cost,distance,weight,max_cost,max_distance,max_weight): 
    cost_score=1-(cost/max_cost)  
    distance_score=1-(distance/max_distance)  
    capacity_score=1-(weight/max_weight) 
    avg_score=(cost_score+distance_score+capacity_score)/3 
    final_score=avg_score*100 
    return final_score 
#Freight Combination Analyzer 
def fCombination_Analyzer(data,selection): 
    print("="*60) 
    print("\t Freight Combination Analyzer") 
    print("="*60)  
    if len(data)==0: 
        print("ERROR no data found") 
        return 
    n=len(data) 
    r=selection 
    if r==0: 
        print("Selection cannot be 0") 
        return 
    if r>n: 
        print("Selection cannot be greater than the total freight options") 
        return 
    total_combinations=combination(n,r) 
    print("Total Combinations:",total_combinations)
    for f in data: 
        f['cost']=float(f['cost']) 
        f['weight']=float(f['weight']) 
        f['distance']=float(f['distance']) 
    max_cost=max(f['cost'] for f in data) 
    max_weight=max(f['weight'] for f in data) 
    max_distance=max(f['distance'] for f in data) 
    result=[] 
    for c in itertools.combinations(data,r): 
        cost_sum=sum(comb['cost'] for comb in c) 
        weight_sum=sum(comb['weight'] for comb in c) 
        distance_sum=sum(comb['distance'] for comb in c) 
        avg_cost=cost_sum/r 
        avg_weight=weight_sum/r 
        avg_distance=distance_sum/r 
        score=freight_score(avg_cost,avg_distance,avg_weight,max_cost,max_weight,max_distance)
        result.append({'Freight_IDs':[f['freight_ids'] for f in c],"Total_Cost":cost_sum,"Total_Distance":distance_sum,"Total_Weight":weight_sum,"Score":score})
    if(len(result)==0): 
        print("Error No Combinations Found") 
        return 
    result.sort(lambda x:x['Score'],reverse=True)   
    top_results=result[:3] 
    print("="*60) 
    print("\tTop Freight Combinations: ") 
    print("="*60) 
    for index,result in enumerate(top_results,start=1): 
        print("\nRank:",index) 
        print("Freight Options:",",".join(result['Freight_IDs'])) 
        print("Score:",result["Score"]) 
        print("Total_Cost:",result["Total_Cost"]) 
        print("Total_Weight:",result["Total_Weight"]) 
        print("Total_Distance:",result["Total_Distance"]) 
        return top_results  
#Filtered Freights Sequence Permutation
def fSequence_Analyzer(data):  
    print("="*60) 
    print("\t Possible Freight Sequences: ") 
    print("="*60) 
    if(len(data)==0): 
        print("ERROR No data found") 
        return 
    n=len(data) 
    r=n
    if(r==0): 
        print("Selection Count cannot be 0") 
        return  
    total_permutations=permutation(n,r) 
    print("Total no. of permuations: ",total_permutations) 
    for p in data: 
        p["freight_ids"]=float(p["freight_ids"])  
    results=[] 
    for p_data in itertools.permuatations(data,r): 
        results.append({"Frieght":[p['freight_ids'] for p in p_data]}) 
    print("="*60) 
    print("Freight Sequneces: ") 
    print("="*60) 
    for index,result in enumerate(results,start=1): 
        print("Sequence",index,":","->".join(result["pricing_id"]))   
#Batch_ID Generator   
def batch_id_generator(num_batches): 
    if(num_batches<=0): 
        print("The number of IDs need to be greater then 0") 
        return 
    characters=(string.ascii_uppercase+string.digits) 
    ids=[] 
    id_length=4 
    for values in itertools.product(characters,repeat=id_length): 
        batch_id=''.join(values)   
        ids.append(batch_id) 
        if(len(ids)==num_batches): 
            break 
    return ids  
#check sum 
def checksum(batch_ids):  
    values=[] 
    for character in batch_ids: 
        if character.isalpha(): 
            value=ord(character)-ord('A')+1 
        else: 
            value=int(character) 
    values.append(value) 
    checksum=0 
    for index,value in enumerate(values,start=1): 
        checksum+=index*value 
    return checksum  
#batch analyzer 
def batch_analyzer(connection,table,data): 
    print("="*60) 
    print("\tBatch ID Analyzer") 
    print("="*60)  
    if len(data)==0: 
        print("No data found") 
        return 
    num_of_batches=len(data) 
    batch_ids=batch_id_generator(num_of_batches)  
    columns=get_columns(connection,table)
    if "checksum" not in columns: 
     cursor=connection.cursor()  
     cursor.execute(f""" ALTER TABLE `{table}` 
                         ADD COLUMN Checksum varchar(4)""")
     connection.commit() 
     cursor.close()
    cursor=connection.cursor() 
    for row,batch_id in zip(data,batch_ids): 
        old_freight_id=row['freight_id'] 
        checksumv1=checksum(batch_id) 
        cursor.execute( 
            f"""" UPDATE TABLE `{table}` 
                  SET freight_id = %s 
                      checksum = %s 
                  WHERE freight_id = %s """,(batch_id,old_freight_id,checksumv1) 
        )     
        connection.commit() 
        cursor.close() 
        print("No. of freight_ids: ",num_of_batches) 
        print("Generated batch_ids: ") 
        for index,batch_id in enumerate(batch_ids,start=1): 
            checksumv2=checksum(batch_id) 
            print(index,":")
            print("Replaced Freight_ID: ",batch_id) 
            print("Checksum: ",checksumv2)  
#Detecting whether batch_id is tampered with via checksum
def freight_tampering(connection,table): 
    print("="*60) 
    print("\t Freight ID ") 
    print("="*60) 
    cursor=connection.cursor(dictionary=True) 
    cursor.execute(""" SELECT freight_ids,checksum 
                    FROM `{table}`""") 
    records=cursor.fetchall() 
    cursor.close() 
    if len(records)==0: 
        print("No records found") 
        return  
    tampering_detection=False 
    for row in records: 
        batch_id=row["freight_ids"] 
        stored_checksum=row["checksum"] 
        checksumv3=checksum(batch_id) 
        if(stored_checksum!=checksumv3): 
           print("Violation Found in ",batch_id,"True Value: ",stored_checksum,"Calculated Value: ",checksumv3) 
           tampering_detection=True 
        if(tampering_detection==False): 
            print("No violations found, all freight ids are valid") 
        else: 
            print("Violation has been found") 
#main program 
def main(): 
    print("="*60) 
    print("\t Combinational Analysis") 
    print("="*60) 
    connection=database_connection() 
    if connection == None: 
        print("Failed to connect ot database") 
        return 
    tables=get_tables(connection) 
    if len(tables)==0: 
        print("No Tabular Records Found")  
        connection.close()
        return  
    for table in tables: 
        print("Proccessed tables: ") 
        columns=get_columns(connection,table) 
        data_type=get_data(columns) 
        data=fetch_data_table(connection,table) 
        if data_type=="freight": 
            selection_count=2 
            top_combinations=fCombination_Analyzer(data,selection_count) 
            for combination_data in top_combinations: 
                selected_freights=combination_data["freight_ids"] 
                fSequence_Analyzer(selected_freights) 
            freight_ids=[f for f in data["freight_ids"]] 
            batch_analyzer(freight_ids) 
            freight_tampering(connection,table) 
        else: 
            print("Skipping table since it doesn't match the required datatype") 
            connection.close() 
    print("="*60) 
    print("Analysis Complete") 
    print("="*60) 
if __name__ == "__main__":
   main()    








    


