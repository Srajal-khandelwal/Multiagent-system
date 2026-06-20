from src.graph.workflow import final_graph
from rich import print


print("---------------------------------- MuliAgent Research agent system ----------------------------------")
print('press 0 to quit ')



while True :
    print()
    
    topic = input('You : ')

    if topic == '0' : 
        break
    
    res = final_graph.invoke(
        {
            "topic": topic  
        }
    )
    print(res['report'])
    print()