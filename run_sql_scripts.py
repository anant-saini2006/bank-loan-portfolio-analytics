import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
engine = create_engine(os.getenv('DATABASE_URL'))

sql_files = sorted([f for f in os.listdir('sql') if f.endswith('.sql') and f != 'schema.sql'])

with engine.connect() as conn:
    for file in sql_files:
        print(f"\n{'='*80}\nExecuting {file}")
        with open(f'sql/{file}', 'r') as f:
            query = f.read()
            # print the first two lines (comments with Business Question and Finding)
            print("\n".join(query.split('\n')[:2]))
            print('-'*80)
            
            try:
                df = pd.read_sql(text(query), conn)
                print(df.to_markdown(index=False))
            except Exception as e:
                print(f"Error: {e}")
        print(f"{'='*80}\n")
