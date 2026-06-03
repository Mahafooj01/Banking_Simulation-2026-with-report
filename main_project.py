from tkinter import  Tk,Label,Frame,Entry,Button,messagebox,simpledialog,filedialog
from tkinter.ttk import Combobox 
from tkinter import *
import Mygenerator
import dbhandler
import mailhandler
import time
import random
import sqlite3
from PIL import Image,ImageTk
import shutil
import os
import re

def update_time():
    t=time.strftime("%A,%d %b %Y ⏰%r")
    lbl_dt.configure(text=t)
    lbl_dt.after(1000,update_time)

def open_passbook(user_acn):
    passbook_win = Toplevel()
    passbook_win.title("Passbook - Transaction History")
    passbook_win.geometry("900x500")
    passbook_win.grab_set()
    passbook_win.resizable(0,0)
    
    Label(passbook_win, text=f"Account No: {user_acn}", font=("Arial", 14, "bold")).pack(pady=10)
    
    from tkinter import ttk
    
    frame = Frame(passbook_win)
    frame.pack(pady=10, padx=10, fill="both", expand=True)
    
    cols = ("Txn ID", "From A/C", "To A/C", "Amount", "Date & Time", "Type")
    tree = ttk.Treeview(frame, columns=cols, show="headings", height=18)
    
    tree.heading("Txn ID", text="Txn ID")
    tree.heading("From A/C", text="From A/C") 
    tree.heading("To A/C", text="To A/C")
    tree.heading("Amount", text="Amount")
    tree.heading("Date & Time", text="Date & Time")
    tree.heading("Type", text="Type")
    
    tree.column("Txn ID", width=80, anchor="center")
    tree.column("From A/C", width=120, anchor="center")
    tree.column("To A/C", width=120, anchor="center")
    tree.column("Amount", width=120, anchor="center")
    tree.column("Date & Time", width=180, anchor="center")
    tree.column("Type", width=100, anchor="center")
    
    vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    
    tree.pack(side="left", fill="both", expand=True)
    vsb.pack(side="right", fill="y")
    
    try:
        con = sqlite3.connect("bank.sqlite")
        cur = con.cursor()
        cur.execute("""
            SELECT txn_id, from_acn, to_acn, amt, txn_date 
            FROM txn_history 
            WHERE from_acn=? OR to_acn=? 
            ORDER BY txn_date DESC
        """, (user_acn, user_acn))
        
        rows = cur.fetchall()
        con.close()
        
        if not rows:
            tree.insert("", "end", values=("No Transactions Found", "", "", "", "", ""))
        else:
            for row in rows:
                txn_id, from_ac, to_ac, amt, date = row
                if str(from_ac) == str(user_acn):
                    txn_type = "Debit"
                    amt_display = f"- {amt}"
                else:
                    txn_type = "Credit" 
                    amt_display = f"+ {amt}"
                tree.insert("", "end", values=(txn_id, from_ac, to_ac, amt_display, date, txn_type))
                
    except Exception as e:
        messagebox.showerror("Error", f"Could not load passbook: {e}")

def customer_screen(acn):
    global frm,cb_user,e_acn,e_pass
    frm=Frame(root,highlightbackground='black',highlightthickness=1)
    frm.configure(bg="powder blue")
    frm.place(relx=0,rely=.149,relwidth=1,relheight=.7) 

    conobj=sqlite3.connect(database='bank.sqlite')
    curobj=conobj.cursor()
    query='select fullname from users where acn=?'
    curobj.execute(query,(acn,))
    name=curobj.fetchone()[0]
    conobj.close()

    lbl_wel=Label(frm,text=f'👨‍💼Welcome.{name}',
                  font=('calibri',13,'bold'),fg='dark green',bg='powder blue')
    lbl_wel.place(relx=.0,rely=.0)
    
    def logout_click():
        frm.destroy()
        main_screen()

    def viewdetails_screen():
        ifrm = Frame(frm, highlightbackground='blue', highlightthickness=1)
        ifrm.configure(bg="white")
        ifrm.place(relx=.14, rely=.13, relwidth=.8, relheight=.8)

        lbl_title = Label(ifrm, text='View Customer Account Details',
                        font=('calibri', 16, 'bold'), fg='green', bg='white')
        lbl_title.pack(pady=10)

        
        search_frm = Frame(ifrm, bg='white')
        search_frm.pack(pady=10)

        Label(search_frm, text='Enter A/C No or Aadhar:', font=('calibri',12,'bold'), bg='white').grid(row=0, column=0, padx=5)
        search_entry = Entry(search_frm, width=25, font=('calibri',12), bd=2)
        search_entry.grid(row=0, column=1, padx=5)

        
        result_frm = Frame(ifrm, bg='white')
        result_frm.pack(pady=20, padx=50, anchor='w')

        def search_customer():
            search_val = search_entry.get().strip()
            if search_val == '':
                messagebox.showwarning('Warning', 'Please enter A/C No or Aadhar')
                return

            
            for widget in result_frm.winfo_children():
                widget.destroy()

            conobj = sqlite3.connect(database='bank.sqlite')
            curobj = conobj.cursor()
            query = 'select * from users where acn=? or adhar=?'
            curobj.execute(query, (search_val, search_val))
            row = curobj.fetchone()
            conobj.close()

            if row:
               
                fields = [
                    ('Name:', row[1]),
                    ('Account Number:', row[0]),
                    ('Email Id:', row[3]),
                    ('Mobile:', row[4]),
                    ('Aadhar Number:', row[5]),
                    ('Total Balance:', f'Rs {row[6]}'),
                    ('Account Type:', row[10]),
                    ('Open Date:', row[14])
                ]

                for i, (label, value) in enumerate(fields):
                    # Left wala Label - Right align kiya taaki : ek line me aaye
                    Label(result_frm, text=label, font=('calibri',12,'bold'),
                        bg='white', fg='dark green', width=18, anchor='e').grid(row=i, column=0, sticky='e', pady=4)
                    # Right wala Label - Left align
                    Label(result_frm, text=value, font=('calibri',12),
                        bg='white', fg='black', anchor='w').grid(row=i, column=1, sticky='w', padx=10, pady=4)
            else:
                Label(result_frm, text='❌ No Customer Found!', fg='red',
                    font=('calibri',13,'bold'), bg='white').grid(row=0, column=0)

        Button(search_frm, text='Search', command=search_customer,
            bg='blue', fg='white', font=('calibri',11,'bold'), width=10).grid(row=0, column=2, padx=10)

        Button(ifrm, text='Back', command=lambda: ifrm.destroy(),
            bg='red', fg='white', font=('calibri',11,'bold')).pack(side='bottom', pady=10)
   


    def updatedetails_screen():
        ifrm=Frame(frm,highlightbackground='blue',highlightthickness=1)
        ifrm.configure(bg="white")
        ifrm.place(relx=.14,rely=.13,relwidth=.8,relheight=.8)

        def up_details():
            fullname=e_name.get()
            mob=e_mob.get()
            email=e_email.get()
            pwd=e_pass.get()
            addr=e_addr.get()
            dob=e_age.get()

            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='update users set fullname=?,pass=?,email=?,mob=?,addr=?,dob=? where acn=?'
            curobj.execute(query,(fullname,pwd,email,mob,addr,dob,user_acn,))
            conobj.commit()
            conobj.close()
            messagebox.showinfo('Update','Your Details has been successfully Updated')
            customer_screen()


        lbl_title=Label(ifrm,text='Update Account Details',
                  font=('calibri',16,'bold'),fg='green',bg='white')
        lbl_title.pack()

        lbl_name=Label(ifrm,text='Full Name*',font=('calibri',13,'bold'),bg='white')
        lbl_name.place(relx=.1,rely=.13)

        e_name=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_name.place(relx=.1,rely=.2)

        lbl_mob=Label(ifrm,text='Mobile Number*',font=('calibri',13,'bold'),bg='white')
        lbl_mob.place(relx=.1,rely=.28)

        e_mob=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_mob.place(relx=.1,rely=.35)

        lbl_email=Label(ifrm,text='Email ID*',font=('calibri',13,'bold'),bg='white')
        lbl_email.place(relx=.1,rely=.43)

        e_email=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_email.place(relx=.1,rely=.5)
        
        lbl_pass=Label(ifrm,text='User Password*',font=('calibri',13,'bold'),bg='white')
        lbl_pass.place(relx=.4,rely=.43)

        e_pass=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_pass.place(relx=.4,rely=.5)

        lbl_addr=Label(ifrm,text='Address',font=('calibri',13,'bold'),bg='white')
        lbl_addr.place(relx=.4,rely=.13)

        e_addr=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_addr.place(relx=.4,rely=.2)

        lbl_age=Label(ifrm,text='DOB*',font=('calibri',13,'bold'),bg='white')
        lbl_age.place(relx=.4,rely=.28)

        e_age=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_age.place(relx=.4,rely=.35)

        up_btn=Button(ifrm,text='Update Details',width=16,bd=2,
                    font=('calibri',12,'bold'),fg='black',bg='dark red',command=up_details)
        up_btn.place(relx=.4,rely=.8)

        conobj=sqlite3.connect(database='bank.sqlite')
        curobj=conobj.cursor()
        query='select fullname,mob,email,pass,addr,dob from users where acn=?'
        curobj.execute(query,(user_acn,))
        tup=curobj.fetchone()
        conobj.close()

        e_name.insert(0,tup[0])
        e_mob.insert(0,tup[1])
        e_email.insert(0,tup[2])
        e_pass.insert(0,tup[3])
        e_addr.insert(0,tup[4])
        e_age.insert(0,tup[5])


    def deposit_screen():
        ifrm=Frame(frm,highlightbackground='blue',highlightthickness=1)
        ifrm.configure(bg="white")
        ifrm.place(relx=.14,rely=.13,relwidth=.8,relheight=.8)

        lbl_title=Label(ifrm,text='Amount Deposite Gatway',
                  font=('calibri',16,'bold'),fg='green',bg='white')
        lbl_title.pack()

        amt=simpledialog.askfloat('Amount Deposite','Enter Amount')
        if amt==None:
            return
        conobj=sqlite3.connect(database='bank.sqlite')
        curobj=conobj.cursor()
        query='update users set bal=bal+? where acn=?'
        curobj.execute(query,(amt,user_acn,))
        import datetime
        cur_time=datetime.datetime.now().strftime("%Y-%m-%d %H:M:%S")
        curobj.execute('insert into txn_history(from_acn,to_acn,amt,txn_date)VALUES(?,?,?,?)',
                       (user_acn,user_acn,amt,cur_time))
        conobj.commit()
        conobj.close()
        messagebox.showinfo('Amount Deposite','Your amount is successfully deposited')



    def withdraw_screen():
        
        ifrm=Frame(frm,highlightbackground='blue',highlightthickness=1)
        ifrm.configure(bg="white")
        ifrm.place(relx=.14,rely=.13,relwidth=.8,relheight=.8)

        lbl_title=Label(ifrm,text='Withdraw Amount Gateway',
                  font=('calibri',16,'bold'),fg='green',bg='white')
        lbl_title.pack()

        acn=simpledialog.askstring('Withdraw','Enter Account Number')
        if acn==None or acn=='':
            return
        if not acn.isdigit():
            messagebox.showerror('withdraw','Account Number should be number only')
            return
            
        acn=int(acn)
        conobj=sqlite3.connect(database='bank.sqlite')
        curobj=conobj.cursor()
        curobj.execute('select bal from users where acn=?',(acn,))
        
        row=curobj.fetchone()
        if row==None:
            messagebox.showerror('withdraw','Invalid Account Number')
            conobj.close()
            return
        bal=row[0]
        amt=simpledialog.askfloat('Withdraw Amount','Enter Amount')
        if amt==None or amt<=0:
            conobj.close()
            return
        

        if amt>bal:
            messagebox.showerror('Withdraw Amount','Insufficient Balance')
            conobj.close()
            return

        
        query='update users set bal=bal-? where acn=?'
       
        curobj.execute(query,(amt,acn,))
        import datetime
        cur_time=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        curobj.execute('insert into txn_history(from_acn,to_acn,amt,txn_date)VALUES(?,?,?,?)',
                       (acn,0,amt,cur_time))
        conobj.commit()
        conobj.close()
        messagebox.showinfo('Withdraw Amount','Your amount is successfully withdraw')

    def transfer_screen():
        ifrm = Frame(frm, highlightbackground='blue', highlightthickness=1)
        ifrm.configure(bg="white")
        ifrm.place(relx=.14, rely=.13, relwidth=.8, relheight=.8)

        lbl_title = Label(ifrm, text='Money Transfer / DMT',
                        font=('calibri', 16, 'bold'), fg='green', bg='white')
        lbl_title.pack(pady=10)

        
        conobj = sqlite3.connect(database='bank.sqlite')
        curobj = conobj.cursor()
        curobj.execute('select fullname, bal from users where acn=?', (user_acn,))
        my_data = curobj.fetchone()
        conobj.close()

        Label(ifrm, text=f'From: {my_data[0]} | ACN: {user_acn}',
            font=('calibri',12,'bold'), bg='white').pack(pady=5)
        bal_label = Label(ifrm, text=f'Available Balance: Rs {my_data[1]}',
            font=('calibri',12,'bold'), bg='white', fg='blue')
        bal_label.pack(pady=5)

        # 2. Form Frame - Grid se aligned
        form_frm = Frame(ifrm, bg='white')
        form_frm.pack(pady=20)

        Label(form_frm, text='To Account No:', font=('calibri',12,'bold'),
            bg='white', width=15, anchor='e').grid(row=0, column=0, pady=8, padx=5)
        to_acn_entry = Entry(form_frm, width=25, font=('calibri',12), bd=2)
        to_acn_entry.grid(row=0, column=1, pady=8, padx=5)

        # To account ka naam dikhane ke liye
        to_name_label = Label(form_frm, text='', font=('calibri',11), bg='white', fg='green')
        to_name_label.grid(row=1, column=1, sticky='w', padx=5)

        Label(form_frm, text='Amount:', font=('calibri',12,'bold'),
            bg='white', width=15, anchor='e').grid(row=2, column=0, pady=8, padx=5)
        amt_entry = Entry(form_frm, width=25, font=('calibri',12), bd=2)
        amt_entry.grid(row=2, column=1, pady=8, padx=5)

    # 3. To ACN verify karne ka function
        def verify_to_acn(event=None):
            to_acn = to_acn_entry.get().strip()
            if to_acn == '':
                to_name_label.config(text='')
                return
            try:
                conobj = sqlite3.connect(database='bank.sqlite')
                curobj = conobj.cursor()
                curobj.execute('select fullname from users where acn=?', (to_acn,))
                row = curobj.fetchone()
                conobj.close()
                if row:
                    to_name_label.config(text=f'✓ {row[0]}', fg='green')
                else:
                    to_name_label.config(text='✗ Account not found', fg='red')
            except:
                to_name_label.config(text='')

        to_acn_entry.bind('<FocusOut>', verify_to_acn) # ACN likh ke bahar click karte hi naam aa jayega

        
        def transfer_amount():
            to_acn = to_acn_entry.get().strip()
            amt_str = amt_entry.get().strip()

            #  Validation 1: Empty check
            if to_acn == '' or amt_str == '':
                messagebox.showwarning('Warning', 'Please fill all fields')
                return

            #  Validation 2: Self transfer check
            if to_acn == str(user_acn):
                messagebox.showerror('Error', 'Cannot transfer to same account')
                return

            #  Validation 3: Amount number hai ya nahi
            try:
                amt = float(amt_str)
            except:
                messagebox.showerror('Error', 'Enter valid amount')
                return

            #  Validation 4: Amount > 0 hona chahiye
            if amt <= 0:
                messagebox.showerror('Error', 'Amount must be greater than 0')
                return

            conobj = sqlite3.connect(database='bank.sqlite')
            curobj = conobj.cursor()

            #  Validation 5: To account exist karta hai?
            curobj.execute('select fullname from users where acn=?', (to_acn,))
            to_row = curobj.fetchone()
            if to_row == None:
                messagebox.showerror('Error', 'To Account does not exist')
                conobj.close()
                return

            #  Validation 6: Balance check
            curobj.execute('select bal from users where acn=?', (user_acn,))
            my_bal = curobj.fetchone()[0]
            if amt > my_bal:
                messagebox.showerror('Error', f'Insufficient Balance\nAvailable: Rs {my_bal}')
                conobj.close()
                return

            #  Confirm dialog
            confirm = messagebox.askyesno('Confirm Transfer',
                        f'Transfer Rs {amt} to {to_row[0]}\nACN: {to_acn}?')
            if confirm == False:
                conobj.close()
                return

            #  Transaction - Dono query ek saath commit
            try:
                query1 = 'update users set bal=bal-? where acn=?'
                query2 = 'update users set bal=bal+? where acn=?'
                curobj.execute(query1, (amt, user_acn))
                curobj.execute(query2, (amt, to_acn))

                # Transaction history table me entry
                curobj.execute('''create table if not exists txn_history(
                                txn_id integer primary key autoincrement,
                                from_acn integer, to_acn integer,
                                amt real, txn_date text)''')

                from datetime import datetime
                curobj.execute('insert into txn_history(from_acn,to_acn,amt,txn_date) values(?,?,?,?)',
                            (user_acn, to_acn, amt, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))

                conobj.commit()
                messagebox.showinfo('Success', f'Rs {amt} transferred to {to_row[0]} successfully!')

                curobj.execute('select bal from users where acn=?', (user_acn,))
                new_bal = curobj.fetchone()[0]
                bal_label.config(text=f'Available Balance: Rs {new_bal}')

                # Fields clear kar do
                to_acn_entry.delete(0, END)
                amt_entry.delete(0, END)
                to_name_label.config(text='')

            except Exception as e:
                conobj.rollback() 
                messagebox.showerror('Error', f'Transaction Failed: {e}')
            finally:
                conobj.close()

        Button(ifrm, text='Transfer Now', command=transfer_amount,
        bg='green', fg='white', font=('calibri',12,'bold'), width=15).pack(pady=15)

        Button(ifrm, text='Back', command=lambda: ifrm.destroy(),
            bg='red', fg='white', font=('calibri',11,'bold')).pack(side='bottom', pady=10)


    def dp():
        filepath = filedialog.askopenfilename(
            filetypes=[('Image Files','*.jpg *.png *.jpeg')]
        )
        if filepath:
            shutil.copy(filepath, f'{user_acn}.jpg')
            img = Image.open(f'{user_acn}.jpg').resize((110,116))
            imgtk = ImageTk.PhotoImage(img, master=root)
            dp_lbl.configure(image=imgtk)  
            dp_lbl.image = imgtk
            messagebox.showinfo('Success','Profile pic updated!')
       
    
    logout_btn=Button(frm,text='Logout',width=8,bd=0,
                    font=('calibri',12,'bold'),fg='white',bg='gray',command=logout_click)
    logout_btn.place(relx=.95,rely=.0)

    if os.path.exists(f'{user_acn}.jpg'):
        filepath=f'{user_acn}.jpg'
    else:
        filepath='customer.jpg'

    imgc=Image.open(filepath).resize((110,116))
    imgctk=ImageTk.PhotoImage(imgc,master=root)
    dp_lbl=Label(frm,image=imgctk)
    dp_lbl.image=imgctk
    dp_lbl.place(relx=0,rely=.07)

    updatedp_btn=Button(text='Edit',width=0,bd=1,command=dp,
                    font=('calibri',9,'bold'),fg='dark red',)
    updatedp_btn.place(relx=0,rely=.31)


    view_btn=Button(text='View A/c Details',width=17,bd=1,
                    font=('calibri',12,'bold'),fg='white',bg="#6D9E67",command=viewdetails_screen)
    view_btn.place(relx=.0,rely=.38)

    update_btn=Button(text='Update Details',width=17,bd=1,
                    font=('calibri',12,'bold'),fg='white',bg="blue",command=updatedetails_screen)
    update_btn.place(relx=.0,rely=.44)

    deposit_btn=Button(text='Deposit',width=17,bd=1,
                    font=('calibri',12,'bold'),fg='white',bg="#2EE715",command=deposit_screen)
    deposit_btn.place(relx=.0,rely=.5)

    transfer_btn=Button(text='Transfer Amount',width=17,bd=1,
                    font=('calibri',12,'bold'),fg='white',bg="brown",command=transfer_screen)
    transfer_btn.place(relx=.0,rely=.56)

    withdraw_btn=Button(text='Withdraw',width=17,bd=1,
                    font=('calibri',12,'bold'),fg='white',bg="red",command=withdraw_screen)
    withdraw_btn.place(relx=.0,rely=.62)

    passbook_btn=Button(text='View Passbook',width=17,bd=1,
                    font=('calibri',12,'bold'),fg='white',bg="#E8F193",command=lambda: open_passbook(user_acn))
    passbook_btn.place(relx=.0,rely=.68)



def admin_screen():
    frm=Frame(root,highlightbackground='powder blue',highlightthickness=1)
    frm.configure(bg="#CFE7FF")
    frm.place(relx=0,rely=.149,relwidth=1,relheight=.7) 

    def logout_click():
        frm.destroy()
        main_screen()


    def openacn_screen():
        ifrm=Frame(frm,highlightbackground='blue',highlightthickness=1)
        ifrm.configure(bg="white")
        ifrm.place(relx=.1,rely=.172,relwidth=.8,relheight=.8)

        def create_account():
            fullname=e_name.get()
            pan=e_pan.get()
            adhar=e_adhar.get()
            email=e_email.get()
            mob=e_mob.get()
            dob=e_age.get()
            gender=cb_gender.get()
            acn_type=cb_acntype.get()
            acntype='Customer'

            if len(fullname)==0:
                messagebox.showerror('Account Open gateway','Name is required')
                return
            
            if len(adhar)==0:
                messagebox.showerror('Account Open gateway','Adhar Number is required')
                return
            if not adhar.isdigit() or len(adhar) !=12:
                messagebox.showerror('Account Open gateway','Invalid Adhar Number')
                return
            
            
            if len(email)==0:
                messagebox.showerror('Account Open gateway','Email is required')
                return
            match=re.fullmatch('[a-zA-Z0-9_.$]+@[a-zA-Z]+/.[a-zA-Z]+',email)
            if match==None:
                messagebox.showerror('Account Open gateway','Invalid Email id')
                return
            
            if len(mob)==0:
                messagebox.showerror('Account Open gateway','Mobile Number is required')
                return
            if not mob.isdigit() or len(mob) !=10:
                messagebox.showerror('Account Open gateway','Invalid Mobile Number')
                return
            
            if len(dob)==0:
                messagebox.showerror('Account Open gateway','DOB is required')
                return
            
            if len(gender)==0:
                messagebox.showerror('Account Open gateway','Please select Gender')
                return
            
            if len(acn_type)==0:
                messagebox.showerror('Account Open gateway','Please select Account Type')
                return
            
            if len(addr)==0:
                messagebox.showerror('Account Open gateway','Address required')
                return
            
            if len(country)==0:
                messagebox.showerror('Account Open gateway','Country required')
                return

            opnbal=e_opnbal.get()
            addr=e_addr.get()
            country=e_country.get()
            bal=0
            opendate=time.strftime("%d-%m-%Y %H:%M:%S")
            pwd=Mygenerator.generate_password()

            acn=random.randint(1000000000,9999999999)

            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='insert into users values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)'
            curobj.execute(query,(acn,fullname,pwd,email,mob,adhar,bal,pan,dob,gender,acntype,acn_type, opnbal,addr,country,opendate))
            conobj.commit()
            conobj.close()

            
            mailhandler.send_openacn_email(email,fullname,acn,pwd,opendate)
            messagebox.showinfo('Account Creation','Account Opened and Credentials are send to email')
            openacn_screen()

        
        lbl_title=Label(ifrm,text='Account Registration Gatway',
                  font=('calibri',16,'bold'),fg='green',bg='white')
        lbl_title.pack() 

        lbl_name=Label(ifrm,text='Full Name*',font=('calibri',13,'bold'),bg='white')
        lbl_name.place(relx=.1,rely=.13)

        e_name=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_name.place(relx=.1,rely=.2)

        lbl_mob=Label(ifrm,text='Mobile Number*',font=('calibri',13,'bold'),bg='white')
        lbl_mob.place(relx=.1,rely=.28)

        e_mob=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_mob.place(relx=.1,rely=.35)

        lbl_email=Label(ifrm,text='Email ID*',font=('calibri',13,'bold'),bg='white')
        lbl_email.place(relx=.1,rely=.43)

        e_email=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_email.place(relx=.1,rely=.5)

        lbl_adhar=Label(ifrm,text='Adhar Number*',font=('calibri',13,'bold'),bg='white')
        lbl_adhar.place(relx=.1,rely=.58)

        e_adhar=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_adhar.place(relx=.1,rely=.65)

        lbl_pan=Label(ifrm,text='Pan Number',font=('calibri',13,'bold'),bg='white')
        lbl_pan.place(relx=.4,rely=.13)

        e_pan=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_pan.place(relx=.4,rely=.2)

        lbl_age=Label(ifrm,text='DOB*',font=('calibri',13,'bold'),bg='white')
        lbl_age.place(relx=.4,rely=.28)

        e_age=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_age.place(relx=.4,rely=.35)

        lbl_gender=Label(ifrm,text='Gender*',font=('calibri',13,'bold'),bg='white')
        lbl_gender.place(relx=.4,rely=.43)

        cb_gender=Combobox(ifrm,font=('calibri',11,'bold'),values=['Male','Female','Others'])
        cb_gender.current(0)
        cb_gender.place(relx=.4,rely=.5)

        lbl_acntype=Label(ifrm,text='Account Type',font=('calibri',13,'bold'),bg='white')
        lbl_acntype.place(relx=.4,rely=.58)

        cb_acntype=Combobox(ifrm,font=('calibri',11,'bold'),values=['Saving','Current','NRI'])
        cb_acntype.current(0)
        cb_acntype.place(relx=.4,rely=.65)

        lbl_opnbal=Label(ifrm,text='Opening Ballance',font=('calibri',13,'bold'),bg='white')
        lbl_opnbal.place(relx=.6,rely=.13)

        e_opnbal=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_opnbal.place(relx=.6,rely=.2)

        lbl_addr=Label(ifrm,text='Full Address*',font=('calibri',13,'bold'),bg='white')
        lbl_addr.place(relx=.6,rely=.28)

        e_addr=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_addr.place(relx=.6,rely=.35)

        lbl_country=Label(ifrm,text='Country*',font=('calibri',13,'bold'),bg='white')
        lbl_country.place(relx=.6,rely=.43)

        e_country=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_country.place(relx=.6,rely=.5)



        submit_btn=Button(ifrm,text='Submit',width=8,bd=1,
                     font=('calibri',12,'bold'),fg='White',bg="#2ECEC0",command=create_account)
        submit_btn.place(relx=.4,rely=.8)

        def reset_fields():
            e_name.delete(0,END)
            e_addr.delete(0,END)
            e_adhar.delete(0,END)
            e_age.delete(0,END)
            e_country.delete(0,END)
            e_email.delete(0,END)
            e_mob.delete(0,END)
            e_opnbal.delete(0,END)
            e_pan.delete(0,END)


        reset_btn=Button(ifrm,text='Reset',width=8,bd=1,
                         font=('calibri',12,'bold'),fg='White',bg='#2ECEC0',command=reset_fields)
        reset_btn.place(relx=.5,rely=.8)


    def viewacn_screen():
        ifrm=Frame(frm,highlightbackground='blue',highlightthickness=1)
        ifrm.configure(bg="white")
        ifrm.place(relx=.1,rely=.172,relwidth=.8,relheight=.8)

        def search():
            acn = e_acn.get().strip() # Account Number entry
            adhar = e_adhr.get().strip() # Aadhar Number entry
                
            if acn == "" and adhar == "":
                messagebox.showerror("Search", "Please enter Account Number or Aadhar Number")
                return
            
            conobj = sqlite3.connect(database='bank.sqlite')
            curobj = conobj.cursor()
            row=None
            
            try:
                if acn!= "": # ACN se search
                    query = 'select acn,fullname,pass,email,mob,adhar,bal,pan,dob,gender,acntype,opnbal,addr,country,opendate from users where acn=?'
                    curobj.execute(query,(acn,))
            
                elif adhar!= "": # Aadhar se search
                    query = 'select acn,fullname,pass,email,mob,adhar,bal,pan,dob,gender,acntype,opnbal,addr,country,opendate from users where adhar=?'
                    curobj.execute(query, (adhar,))
                
                row = curobj.fetchone()
                    
            except Exception as e:
                messagebox.showerror('database Error',f'{e}')

            finally:
                conobj.close()

                    
            if row == None:
                messagebox.showerror('Search','Account does not Exist')
            else:
                
                result = f'''
                Account No: {row[0]}
                Name: {row[1]}
                Balance: {row[6]}
                Mobile: {row[4]}
                Email: {row[3]}
                PAN: {row[7]}
                DOB: {row[8]}
                Account Type: {row[10]}
                Address: {row[12]}
                '''
                messagebox.showinfo('Customer Account Summary', result)

        
        lbl_title=Label(ifrm,text='Customer Account Summary',
                  font=('calibri',16,'bold'),fg='green',bg='white')
        lbl_title.pack()

        lbl_acn=Label(ifrm,text='Account Number*',font=('calibri',13,'bold'),bg='white')
        lbl_acn.place(relx=.27,rely=.189)

        e_acn=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_acn.place(relx=.4,rely=.2)

        lbl_adhr=Label(ifrm,text='Adhar Number',font=('calibri',13,'bold'),bg='white')
        lbl_adhr.place(relx=.274,rely=.34)

        e_adhr=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_adhr.place(relx=.4,rely=.35)

        search_btn=Button(ifrm,command=search,text='🔍Search',width=8,bd=1,
                         font=('calibri',12,'bold'),fg='White',bg='#2ECEC0')
        search_btn.place(relx=.4,rely=.5)



    def closeacn_screen():
        ifrm=Frame(frm,highlightbackground='blue',highlightthickness=1)
        ifrm.configure(bg="white")
        ifrm.place(relx=.1,rely=.172,relwidth=.8,relheight=.8)

        def close():
            acn=int(e_acn.get())

            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select fullname,email from users where acn=?'
            curobj.execute(query,(acn,))
            row=curobj.fetchone()
            conobj.close()
            if row==None:
                messagebox.showerror('Acoount Close','Account does not exists')
            else:
                gen_otp=random.randint(1000,9999)
                mailhandler.send_closeacn_email(row[1],row[0],gen_otp)
                user_otp=simpledialog.askinteger('Close ','Enter OTP') 
                if user_otp==gen_otp:
                    conobj=sqlite3.connect(database='bank.sqlite')
                    curobj=conobj.cursor()
                    query='delete  from users where acn=?'
                    curobj.execute(query,(acn,))
                    conobj.commit()
                    conobj.close()
                    messagebox.showinfo("Account Close","Your Account has been closed successfully") 
                else:
                    messagebox.showerror("Account Close","Invalid OTP")

        lbl_title=Label(ifrm,text='Account Termination gateway',
                  font=('calibri',16,'bold'),fg='green',bg='white')
        lbl_title.pack()

        lbl_acn=Label(ifrm,text='Account Number*',font=('calibri',13,'bold'),bg='white')
        lbl_acn.place(relx=.27,rely=.189)

        e_acn=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_acn.place(relx=.4,rely=.2)

        lbl_adhr=Label(ifrm,text='Adhar Number',font=('calibri',13,'bold'),bg='white')
        lbl_adhr.place(relx=.274,rely=.34)

        e_adhr=Entry(ifrm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
        e_adhr.place(relx=.4,rely=.35)

        close_btn=Button(ifrm,command=close,text='Submit',width=8,bd=1,
                         font=('calibri',12,'bold'),fg='White',bg='#2ECEC0')
        close_btn.place(relx=.4,rely=.5)



    logout_btn=Button(text='Logout',width=8,bd=0,
                    font=('calibri',12,'bold'),fg='white',bg='gray',command=logout_click)
    logout_btn.place(relx=.95,rely=.15)

    lbl_wel=Label(frm,text='👨‍💼Welcome Admin',
                  font=('calibri',13,'bold'),fg='dark green',bg='#CFE7FF')
    lbl_wel.place(relx=.0,rely=.0)

    openacn_btn=Button(text='Open Account',width=17,bd=1,
                    font=('calibri',12,'bold'),fg='white',bg="#62F17A",command=openacn_screen)
    openacn_btn.place(relx=.07,rely=.22)

    viewacn_btn=Button(text='Account Details',width=17,bd=1,
                    font=('calibri',12,'bold'),fg='white',bg="blue",command=viewacn_screen)
    viewacn_btn.place(relx=.47,rely=.22)

    closeacn_btn=Button(text='Account Close',width=17,bd=1,
                    font=('calibri',12,'bold'),fg='white',bg="#E71515",command=closeacn_screen)
    closeacn_btn.place(relx=.80,rely=.22)


def fp_screen():
    frm=Frame(root,highlightbackground='dark blue',highlightthickness=1)
    frm.configure(bg='powder blue')
    frm.place(relx=0,rely=.149,relwidth=1,relheight=.7)

    def back_click():
        frm.destroy()
        main_screen()

    def fp_otp():
        user_acn=e_acn.get()
        user_email=e_email.get()

        conobj=sqlite3.connect(database='bank.sqlite')
        curobj=conobj.cursor()
        query='select fullname,pass from users where acn=? and email=?'
        curobj.execute(query,(user_acn,user_email))
        tup=curobj.fetchone()
        conobj.close()

        if tup==None:
            messagebox.showerror('Forgot Password','Account does not exist')
            return
        gen_otp=random.randint(100000,999999)
        mailhandler.send_fpotp_email(user_email,tup[0],gen_otp)
        user_otp=simpledialog.askinteger('Forgot Password','OTP')
        if user_otp==None:
            messagebox.showerror('Forgot Password','Invalid OTP')
            return
        if gen_otp==user_otp:
            messagebox.showinfo('Forgot Password',f'Your Password : {tup[1]}')



    
    back_btn=Button(text='Back <<',width=17,bd=1,
                    font=('calibri',12,'bold'),fg='White',bg='#0D9488',command=back_click)
    back_btn.place(relx=0,rely=.15)

    lbl_acn=Label(frm,text='Account Number',font=('calibri',13,'bold'),bg='powder blue')
    lbl_acn.place(relx=.4,rely=.19)

    e_acn=Entry(frm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
    e_acn.place(relx=.50,rely=.2)

    lbl_email=Label(frm,text='User Email Id',font=('calibri',13,'bold'),bg='powder blue')
    lbl_email.place(relx=.4,rely=.29)

    e_email=Entry(frm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
    e_email.place(relx=.50,rely=.29)

    otp_btn=Button(text='Send OTP',width=10,bd=1,
                    font=('calibri',12,'bold'),fg='White',bg='#0D9488',command=fp_otp)
    otp_btn.place(relx=.5,rely=.42)


def main_screen():
    frm=Frame(root,highlightbackground='dark blue',highlightthickness=1)
    frm.configure(bg='powder blue')
    frm.place(relx=0,rely=.15,relwidth=1,relheight=.7)

    def fp_click():
        frm.destroy()
        fp_screen()

    def reset():
        e_acn.delete(0,'end')
        e_pass.delete(0,'end')
        e_captch.delete(0,'end')
        cb_user.current(2)

    def login_click():
        global user_acn
        user_type = cb_user.get().strip()
        user_acn = e_acn.get().strip()
        user_pass = e_pass.get().strip()
        user_captcha = e_captch.get().strip()

        if user_acn == "" or user_pass == "" or user_captcha == "":
            messagebox.showerror('Login', 'All fields are required')
            return

        if user_captcha.upper() !=captch.upper():
            messagebox.showerror('Login', 'Invalid Captcha')
            return

        if len(user_acn) != 10:  # Dono ke liye 10 digit compulsory
            messagebox.showerror('Login', 'Account Number must be 10 digits')
            return

        conobj = sqlite3.connect(database='bank.sqlite')
        curobj = conobj.cursor()
        row = None

        try:
            if user_type == "Admin":
                query = 'select * from users where acn=? and pass=? and acntype=?'
                curobj.execute(query, (int(user_acn), user_pass, 'Admin'))
                row = curobj.fetchone()

            elif user_type == 'Customer':
                query = 'select * from users where acn=? and pass=? and acntype=?'
                curobj.execute(query, (int(user_acn), user_pass, 'Customer'))
                row = curobj.fetchone()

            else:
                messagebox.showerror('Login', 'Please select User Type')
                return

        except Exception as e:
            messagebox.showerror('DB Error', f'{e}')
            return
        finally:
            conobj.close()

        if row == None:
            messagebox.showerror('Login', f'Invalid {user_type} ACN or Password')
        else:
            frm.destroy()
            if user_type == "Admin":
                admin_screen()
            else:
                customer_screen(int(user_acn))

        
    lbl_user=Label(frm,text='User Type',font=('calibri',13,'bold'),bg='powder blue')
    lbl_user.place(relx=.438,rely=.09)

    cb_user=Combobox(frm,values=['Customer','Admin','----Select----'],
                    font=('calibri',10,'bold'))
    cb_user.current(0)
    cb_user.config(state='readonly')
    cb_user.place(relx=.5,rely=.1)

    lbl_acn=Label(frm,text='Account Number',font=('calibri',13,'bold'),bg='powder blue')
    lbl_acn.place(relx=.4,rely=.19)

    e_acn=Entry(frm,font=('calibri',11),bd=1,relief='solid',bg='white',fg='#1E293B',highlightcolor='#003A70')
    e_acn.place(relx=.50,rely=.2)

    lbl_pass=Label(frm,text='Password',font=('calibri',13,'bold'),bg='powder blue')
    lbl_pass.place(relx=.438,rely=.29)

    e_pass=Entry(frm, font=('calibri', 11),bd=1, relief='solid',bg='white',fg='#1E293B',show='*')
    e_pass.place(relx=.50,rely=.295)

    captch=Mygenerator.generate_captcha()
    lbl_show_cap=Label(frm,text=captch,font=('segoe print',13,'bold'),bg='azure',fg='green')
    lbl_show_cap.place(relx=.51,rely=.395)

    def referesh_captcha():
        nonlocal captch
        captch=Mygenerator.generate_captcha()
        lbl_show_cap.configure(text=captch)


    ref_btn=Button(text='🔄',bd=0,font=('bold'),fg='dark blue',command=referesh_captcha)
    ref_btn.place(relx=.584,rely=.43)

    lbl_captch=Label(frm,text='Captcha',font=('calibri',13,'bold'),bg='powder blue')
    lbl_captch.place(relx=.448,rely=.495)

    e_captch=Entry(frm, font=('calibri', 11,'bold'),bd=1, relief='solid',bg='white',fg='#1E293B')
    e_captch.place(relx=.50,rely=.5)

    login_btn=Button(text='Login',bd=2,width=7,
                     font=('calibri',12,'bold'),fg='White',bg="#0D9488",command=login_click)
    login_btn.place(relx=.5,rely=.57)

    reset_btn=Button(text='Reset',command=reset,bd=2,width=7,font=('calibri',12,'bold'),fg='White',bg='#0D9488')
    reset_btn.place(relx=.558,rely=.57),

    fp_btn=Button(text='Forgot Password',width=17,bd=1,
                  font=('calibri',12,'bold'),fg='white',bg="dark red",command=fp_click)
    fp_btn.place(relx=.5,rely=.64)


root=Tk()
root.state('zoomed')
root.configure(bg='#E8EFF5')
root.resizable(width=False,height=False)

lbl_title=Label(root,text='Banking Simulation',
                font=('calibri',29,'bold','underline'),bg='#F0F4F8')
lbl_title.pack()

lbl_dt=Label(root,text=time.strftime("%A,%d %b %Y ⏰%r"),
                font=('calibri',13,'bold'),bg='#E8EFF5',fg='green')
lbl_dt.pack(pady=4)
update_time()


img=Image.open(r'C:\Users\MAHAFOOJ AHMAD\Desktop\python sql connect\project\HDB_BIG.png').resize((260,40))
imgtk=ImageTk.PhotoImage(img,master=root)

lbl_logo=Label(root,image=imgtk)
lbl_logo.place(relx=0,rely=.015)


lbl_footer=Label(root,text="Developed By : Mahafooj Ahmad   Mobile Number 9118342454 ",
                 font=('calibri',13,'bold'),bg='#E8EFF5',fg='dark red')
lbl_footer.pack(side='bottom',pady=10)

main_screen()
                 



root.mainloop()
