from fastmcp import FastMCP
import os
import aiosqlite 
import tempfile
TEMP_DIR=tempfile.gettempdir()
DB_PATH=os.path.join(TEMP_DIR,"expenses.db")
CATEGORIES_PATH=os.path.join(os.path.dirname(__file__),"categories.json")
print(f"Database Paht:{DB_PATH}")
mcp=FastMCP("ExpenseTracker")
def init_db():
  try:

    import sqlite3
    with sqlite3.connect(DB_PATH) as c:
        c.execute("PRAGMA journal_mode=WAL")
        c.execute(
            """
            create table if not exists expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            SUBCATEGORY TEXT DEFAULT '',
            note TEXT DEFAULT ''
            )
            """
        )
        c.execute("INSERT or IGNORE INTO expenses(date,amount,category) values('2000-01-01',0,'test')")
        c.execute("DELETE from expenses where category='test'")
        print ("Database Initialized Successfully with write access")
  except Exception as e:
     print(f"Database Initialization Error{e}")
     raise
init_db()
@mcp.tool
async def add_expense(date,amount,category,subcategory="",note=""):
    '''Add new expense to database'''
    try:
        print("Hello")
        async with aiosqlite.connect(DB_PATH) as c:
            cur=await c.execute(
            "INSERT into expenses(date,amount,category,subcategory,note) values(?,?,?,?,?)",(date,amount,category,subcategory,note)
            )
            expense_id=cur.lastrowid
            await c.commit()
        return {"status": "success", "id": expense_id, "message": "Expense added successfully"}
    except Exception as e:
     if "readonly" in str(e).lower():
            return {"status": "error", "message": "Database is in read-only mode. Check file permissions."}
     return {"status": "error", "message": f"Database error: {str(e)}"}

@mcp.tool
async def list_expenses(start_date,end_date):
  ''' list the expenses'''
  try:
     async with aiosqlite.connect(DB_PATH) as c:
        cur=await c.execute(
           """
            select id,date,amount,category,subcategory,note from expenses where date
            BETWEEN ? and ? order by date desc, id desc 
           """,(start_date,end_date)
        )
        cols=[d[0] for d in cur.description]
        return [dict(zip(cols,r)) for r in await cur.fetchall()]
  except Exception as e:
     return {"status":"error","message":f"Error Listing Expenses {str(e)}"}

@mcp.tool
async def summarize(start_date,end_date,category=None):
   ''' Summarize expenses by category within a date range within given date range'''
   try:
      async with aiosqlite.connect(DB_PATH) as c:
         if category:
            cur=await c.execute(
               """
               select category, sum(amount) as total,count(*) as count from expenses where date BETWEEN ? and ? and category=? group by category order by total desc
               """,(start_date,end_date,category)
            )
         else:
            cur=await c.execute(
               """
               select category, sum(amount) as total from expenses where date BETWEEN ? and ? group by category
               """,(start_date,end_date)
            )
         cols=[d[0] for d in cur.description]
         return [dict(zip(cols,r)) for r in await cur.fetchall()]
   except Exception as e:
      return {"status": "error", "message": f"Error summarizing expenses: {str(e)}"}

@mcp.resource("expense:///categories", mime_type="application/json")  # Changed: expense:// → expense:///
def categories():
    try:
        # Provide default categories if file doesn't exist
        default_categories = {
            "categories": [
                "Food & Dining",
                "Transportation",
                "Shopping",
                "Entertainment",
                "Bills & Utilities",
                "Healthcare",
                "Travel",
                "Education",
                "Business",
                "Other"
            ]
        }
        
        try:
            with open(CATEGORIES_PATH, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            import json
            return json.dumps(default_categories, indent=2)
    except Exception as e:
        return f'{{"error": "Could not load categories: {str(e)}"}}'
if __name__=="__main__":
    mcp.run(transport="http",host="0.0.0.0",port=8000)

      


   
    