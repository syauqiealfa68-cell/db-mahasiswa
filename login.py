import re
import streamlit as st
import mysql.connector
import mahasiswa
from database import koneksi


db = koneksi()


# Mengecek status login
if "login" not in st.session_state:
    st.session_state["login"] = False


# =====================
# HALAMAN LOGIN
# =====================

if not st.session_state["login"]:

    st.title("Aplikasi Manajemen Data Mahasiswa")

    pilihan = st.radio(
        "Pilih Aktivitas",
        ["Login", "Register"],
        horizontal=True
    )

    # LOGIN
    if pilihan == "Login":

        st.subheader("Login Admin")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Masuk"):

            if not username.strip() or not password:
                st.error("Username dan password wajib diisi!")
            else:
                db = koneksi()
                cursor = db.cursor()

                sql = "SELECT * FROM users WHERE username=%s AND password=%s"
                cursor.execute(sql, (username.strip(), password))

                hasil = cursor.fetchone()

                cursor.close()
                db.close()

                if hasil:
                    st.session_state["login"] = True
                    st.session_state["username"] = username.strip()
                    st.rerun()
                else:
                    st.error("Login Gagal! Username atau password salah.")

    # REGISTER
    elif pilihan == "Register":

        st.subheader("Pendaftaran Admin Baru")

        nama = st.text_input("Nama *")
        err_nama = st.empty()

        username = st.text_input("Username Baru *")
        err_username = st.empty()

        password = st.text_input("Password Baru *", type="password")
        err_password = st.empty()

        if st.button("Daftar"):

            nama = nama.strip()
            username = username.strip()
            valid = True

            # ---- Validasi Nama ----
            if not nama:
                err_nama.markdown(":red[**Nama wajib diisi!**]")
                valid = False
            elif len(nama) < 3:
                err_nama.markdown(":red[Nama minimal 3 karakter!]")
                valid = False
            elif not re.fullmatch(r"[A-Za-z\s.',\-]+", nama):
                err_nama.markdown(
                    ":red[Nama hanya boleh berisi huruf dan spasi!]"
                )
                valid = False

            # ---- Validasi Username ----
            if not username:
                err_username.markdown(":red[**Username wajib diisi!**]")
                valid = False
            elif not re.fullmatch(r"[A-Za-z0-9_]{4,20}", username):
                err_username.markdown(
                    ":red[Username 4-20 karakter, hanya huruf, angka, "
                    "dan underscore (_), tanpa spasi!]"
                )
                valid = False

            # ---- Validasi Password ----
            if not password:
                err_password.markdown(":red[**Password wajib diisi!**]")
                valid = False
            elif len(password) < 6:
                err_password.markdown(
                    ":red[Password minimal 6 karakter!]"
                )
                valid = False
            elif " " in password:
                err_password.markdown(
                    ":red[Password tidak boleh mengandung spasi!]"
                )
                valid = False

            # ---- Cek duplikasi username & simpan ----
            if valid:
                db = koneksi()
                cursor = db.cursor()

                try:
                    cursor.execute(
                        "SELECT 1 FROM users WHERE username=%s",
                        (username,)
                    )

                    if cursor.fetchone():
                        err_username.markdown(
                            ":red[Username sudah digunakan, "
                            "silakan pilih username lain!]"
                        )
                    else:
                        sql = """
                            INSERT INTO users (id, nama, username, password)
                            VALUES (NEXTVAL(users_id_seq), %s, %s, %s)
                        """
                        cursor.execute(sql, (nama, username, password))
                        db.commit()

                        st.success("Register Berhasil! Silakan login.")

                except mysql.connector.IntegrityError:
                    # Jaga-jaga jika kolom username sudah UNIQUE di database
                    err_username.markdown(
                        ":red[Username sudah digunakan, "
                        "silakan pilih username lain!]"
                    )
                except mysql.connector.Error as e:
                    st.error("Terjadi kesalahan database: " + str(e))
                finally:
                    cursor.close()
                    db.close()


# =====================
# HALAMAN MENU
# =====================

else:
    mahasiswa.tampilkan_menu()
