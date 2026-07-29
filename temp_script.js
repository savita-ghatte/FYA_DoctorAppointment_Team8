
  // ============================================================
  // UNIFIED APP SCRIPT - Login, Role Switching, Dashboard Toggle
  // ============================================================

  (function() {
    'use strict';

    // ---------- DOM refs ----------
    const authOverlay = document.getElementById('authOverlay');
    const loginForm = document.getElementById('loginForm');
    const registerForm = document.getElementById('registerForm');
    const authTabs = document.querySelectorAll('#authToggle .tab');
    const roleOpts = document.querySelectorAll('#roleSelector .role-opt');
    const loginBtn = document.getElementById('loginBtn');
    const loginEmail = document.getElementById('loginEmail');
    const loginPassword = document.getElementById('loginPassword');
    
    // Register fields
    const regBtn = document.getElementById('regBtn');
    const regName = document.getElementById('regName');
    const regEmail = document.getElementById('regEmail');
    const regPassword = document.getElementById('regPassword');
    const regConfirmPassword = document.getElementById('regConfirmPassword');

    const switchToLogin = document.getElementById('switchToLogin');
    const authSub = document.getElementById('authSub');

    const patientDash = document.getElementById('patientDashboard');
    const doctorDash = document.getElementById('doctorDashboard');
    const adminDash = document.getElementById('adminDashboard');
    const allDashboards = [patientDash];

    // patient calendar
    const pCalToggle = document.getElementById('patientCalToggle');
    const pCalWrapper = document.getElementById('patientCalendar');
    const pCalGrid = document.getElementById('pCalGrid');
    const pCalLabel = document.getElementById('pCalLabel');
    const pCalPrev = document.getElementById('pCalPrev');
    const pCalNext = document.getElementById('pCalNext');

    // admin chart
    let adminChartInstance = null;

    // ---------- STATE ----------
    let currentRole = 'patient';
    let isLoginMode = true;
    let pCalMonth = new Date().getMonth();
    let pCalYear = new Date().getFullYear();

    // ---------- AUTH TOGGLE (Login / Register) ----------
    authTabs.forEach(tab => {
      tab.addEventListener('click', function() {
        authTabs.forEach(t => t.classList.remove('active'));
        this.classList.add('active');
        isLoginMode = this.dataset.mode === 'login';
        loginForm.style.display = isLoginMode ? 'block' : 'none';
        registerForm.style.display = isLoginMode ? 'none' : 'block';
        authSub.textContent = isLoginMode ? 'Sign in to your account' : 'Create your account';

         const notifEls = document.querySelectorAll('#notificationCount');
         notifEls.forEach(el => el.textContent = data.notifications || 0);

      });
    });

    // Switch to login from register
    if (switchToLogin) {
      switchToLogin.addEventListener('click', function(e) {
        e.preventDefault();
        document.querySelector('#authToggle .tab[data-mode="login"]').click();
      });
    }

    // ---------- ROLE SELECTOR ----------
    roleOpts.forEach(opt => {
      opt.addEventListener('click', function() {
        roleOpts.forEach(o => o.classList.remove('active'));
        this.classList.add('active');
        currentRole = this.dataset.role;
        const roleNames = { patient: 'Patient', doctor: 'Doctor', admin: 'Admin' };
        loginEmail.placeholder = `${roleNames[currentRole]} email`;
      });
    });

    // ---------- LOGIN ----------
    if (loginBtn) {
    loginBtn.addEventListener('click', function() {
          const email = loginEmail.value.trim();
          const password = loginPassword.value.trim();
          const role = currentRole;
    
          if (!email || !password) {
            alert('Please enter email and password.');
            return;
          }
    
          login(role, email, password);
        });
    }
    
    // ---------- REGISTER ----------
    if (regBtn) {
       regBtn.addEventListener('click', function() {
          const name = regName.value.trim();
          const email = regEmail.value.trim();
          const password = regPassword.value.trim();
          const confirmPassword = regConfirmPassword.value.trim();
          const role = currentRole;
          
          if(!name || !email || !password) {
             alert('Please fill out all fields.');
             return;
          }
          if(password !== confirmPassword) {
             alert('Passwords do not match.');
             return;
          }
          
          const btnSpan = regBtn.querySelector('span');
          const originalText = btnSpan.textContent;
          btnSpan.textContent = 'Creating...';
          
          fetch('http://127.0.0.1:8000/api/register/', {
             method: 'POST',
             headers: { 'Content-Type': 'application/json' },
             body: JSON.stringify({ name, email, password, role })
          })
          .then(res => res.json().then(data => ({status: res.status, body: data})))
          .then(({status, body}) => {
             btnSpan.textContent = originalText;
             if(status === 200 || status === 201) {
                localStorage.setItem('token', body.token);
                localStorage.setItem('role', body.role);
                
                if(authOverlay) authOverlay.classList.add('hidden');
                allDashboards.forEach(d => { if(d) d.classList.remove('active'); });
                
                if (body.role === 'patient') {
                  if(patientDash) patientDash.classList.add('active');
                  initPatientCalendar();
                } else if (body.role === 'doctor') {
                  if(doctorDash) doctorDash.classList.add('active');
                } else if (body.role === 'admin') {
                  if(adminDash) adminDash.classList.add('active');
                  
                }
                
                fetchDashboardData(body.role);
             } else {
                alert(body.error || 'Registration failed');
             }
          }).catch(err => {
             btnSpan.textContent = originalText;
             alert('Network error.');
          });
       });
    }

    document.addEventListener('keydown', function(e) {
      if (e.key === 'Enter' && authOverlay && !authOverlay.classList.contains('hidden')) {
        loginBtn.click();
      }
    });

    // ---------- LOGIN FUNCTION ----------
    function login(role, email, password) {
      const btnSpan = loginBtn.querySelector('span');
      const originalText = btnSpan.textContent;
      btnSpan.textContent = 'Signing in...';
      
      fetch('http://127.0.0.1:8000/api/login/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password, role })
      })
      .then(response => response.json().then(data => ({ status: response.status, body: data })))
      .then(({ status, body }) => {
        btnSpan.textContent = originalText;
        if (status === 200) {
          localStorage.setItem('token', body.token);
          localStorage.setItem('role', body.role);
          
          if(authOverlay) authOverlay.classList.add('hidden');
          allDashboards.forEach(d => { if(d) d.classList.remove('active'); });

          if (role === 'patient') {
            if(patientDash) patientDash.classList.add('active');
            initPatientCalendar();
          } else if (role === 'doctor') {
            if(doctorDash) doctorDash.classList.add('active');
          } else if (role === 'admin') {
            if(adminDash) adminDash.classList.add('active');
            
          }
          
          fetchDashboardData(role);
        } else {
          alert(body.error || 'Login failed');
        }
      })
      .catch(err => {
        btnSpan.textContent = originalText;
        alert('Network error connecting to backend.');
      });
    }

    // ---------- FETCH DASHBOARD DATA ----------
    
    
    // ===== THEME MANAGEMENT =====
    function initTheme() {
      const saved = localStorage.getItem('docxcare-theme');
      const btn = document.getElementById('themeToggleBtn');
      if (saved === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
        document.body.classList.add('dark-mode');
        if (btn) btn.innerHTML = '<i class="fas fa-sun"></i>';
      } else {
        document.documentElement.setAttribute('data-theme', 'light');
        document.body.classList.remove('dark-mode');
        if (btn) btn.innerHTML = '<i class="fas fa-moon"></i>';
      }
    }
    window.setTheme = function(mode) {
      localStorage.setItem('docxcare-theme', mode);
      initTheme();
    };
    const themeBtn = document.getElementById('themeToggleBtn');
    if (themeBtn) {
      themeBtn.addEventListener('click', () => {
        const isDark = document.body.classList.contains('dark-mode') || document.documentElement.getAttribute('data-theme') === 'dark';
        window.setTheme(isDark ? 'light' : 'dark');
      });
    }
    initTheme();

    
    // ===== POPULATE SUB-VIEWS ON SWITCH =====
    function populatePatientSubViews() {
      const token = localStorage.getItem('token');
      if (!token) return;
      const headers = { 'Authorization': 'Bearer ' + token };

      // Populate Find Doctors Full view
      fetch('http://127.0.0.1:8000/api/departments/', { headers })
      .then(r => r.json())
      .then(depts => {
        const sel = document.getElementById('docDeptFull');
        if (sel) {
          let h = '<option value="">All Specializations</option>';
          depts.forEach(d => { h += '<option value="' + d.department_name + '">' + d.department_name + '</option>'; });
          sel.innerHTML = h;
        }
      });

      function loadDoctorsFull() {
        const search = document.getElementById('docSearchFull') ? document.getElementById('docSearchFull').value : '';
        const dept = document.getElementById('docDeptFull') ? document.getElementById('docDeptFull').value : '';
        fetch('http://127.0.0.1:8000/api/doctors/?search=' + encodeURIComponent(search) + '&department=' + encodeURIComponent(dept), { headers })
        .then(r => r.json())
        .then(docs => {
          const container = document.getElementById('patientDoctorsContainerFull');
          if (!container) return;
          if (docs.length === 0) { container.innerHTML = '<p style="padding:20px; color:#666; text-align:center;">No doctors found matching your criteria.</p>'; return; }
          let h = '';
          docs.forEach(d => {
            const initials = d.name ? d.name.substring(0,2).toUpperCase() : 'DR';
            h += '<div class="doctor-card" style="border:1px solid #e6edf8; border-radius:16px; padding:20px; transition:all 0.3s;">' +
              '<div style="display:flex; align-items:center; gap:12px; margin-bottom:12px;">' +
              '<div class="profile-avatar-lg" style="width:50px; height:50px; font-size:16px;">' + initials + '</div>' +
              '<div><div style="font-weight:700; font-size:15px;">' + d.name + '</div>' +
              '<div style="font-size:12px; color:#666;">' + (d.specialization || d.department_name || 'General') + '</div></div></div>' +
              '<div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:12px;">' +
              '<span style="font-size:11px; padding:4px 10px; background:#f0f4fe; border-radius:20px; color:#2a6bff;">' + (d.hospital || 'N/A') + '</span>' +
              '<span style="font-size:11px; padding:4px 10px; background:#f0f4fe; border-radius:20px; color:#2a6bff;">' + (d.experience || 0) + ' yrs exp</span>' +
              '<span style="font-size:11px; padding:4px 10px; background:#f0f4fe; border-radius:20px; color:#2a6bff;">' + (d.rating || 0) + ' ★</span></div>' +
              '<div style="display:flex; justify-content:space-between; align-items:center;">' +
              '<span style="font-weight:700; color:#2a6bff;">₹' + (d.fees || 'N/A') + '</span>' +
              '<button onclick="bookAppointment(' + d.doctor_id + ')" style="padding:8px 18px; border-radius:20px; border:none; background:linear-gradient(135deg,#2a6bff,#6f8fff); color:#fff; font-weight:600; cursor:pointer; font-size:12px;">Book Now</button>' +
              '</div></div>';
          });
          container.innerHTML = h;
        });
      }
      loadDoctorsFull();

      // Wire search and filter events for full view
      const searchFull = document.getElementById('docSearchFull');
      const deptFull = document.getElementById('docDeptFull');
      if (searchFull) searchFull.addEventListener('input', loadDoctorsFull);
      if (deptFull) deptFull.addEventListener('change', loadDoctorsFull);

      // Populate Appointments Full view
      fetch('http://127.0.0.1:8000/api/appointments/', { headers })
      .then(r => r.json())
      .then(appts => {
        // Full appointments
        const fullContainer = document.getElementById('patientAppointmentsContainerFull');
        if (fullContainer) {
          if (appts.length === 0) {
            fullContainer.innerHTML = '<p style="padding:20px; text-align:center; color:#666;">You have no appointments yet. Use Find Doctors to book one!</p>';
          } else {
            let h = '<table style="width:100%; border-collapse:collapse;"><thead><tr><th style="text-align:left; padding:12px; border-bottom:2px solid #e6edf8; font-size:13px;">Doctor</th><th style="text-align:left; padding:12px; border-bottom:2px solid #e6edf8; font-size:13px;">Department</th><th style="text-align:left; padding:12px; border-bottom:2px solid #e6edf8; font-size:13px;">Date & Time</th><th style="text-align:left; padding:12px; border-bottom:2px solid #e6edf8; font-size:13px;">Status</th><th style="text-align:left; padding:12px; border-bottom:2px solid #e6edf8; font-size:13px;">Actions</th></tr></thead><tbody>';
            appts.forEach(a => {
              const statusClass = a.status === 'Completed' ? 'color:#27ae60' : (a.status === 'Pending' ? 'color:#f39c12' : (a.status === 'Cancelled' || a.status === 'Rejected' ? 'color:#e74c3c' : 'color:#2a6bff'));
              let actions = '';
              if (a.status === 'Pending' || a.status === 'Approved') {
                actions = '<button onclick="updateStatus(' + a.appointment_id + ', 'Cancelled')" style="padding:5px 12px; border-radius:15px; border:1px solid #e74c3c; background:transparent; color:#e74c3c; cursor:pointer; font-size:11px;">Cancel</button>';
              }
              h += '<tr><td style="padding:12px; border-bottom:1px solid #f0f4fe;"><strong>' + (a.doctor_name || 'N/A') + '</strong></td>' +
                '<td style="padding:12px; border-bottom:1px solid #f0f4fe;">' + (a.department_name || 'General') + '</td>' +
                '<td style="padding:12px; border-bottom:1px solid #f0f4fe;">' + (a.appointment_date || '') + ' ' + (a.appointment_time || '') + '</td>' +
                '<td style="padding:12px; border-bottom:1px solid #f0f4fe;"><span style="font-weight:600; ' + statusClass + ';">' + a.status + '</span></td>' +
                '<td style="padding:12px; border-bottom:1px solid #f0f4fe;">' + actions + '</td></tr>';
            });
            h += '</tbody></table>';
            fullContainer.innerHTML = h;
          }
        }

        // History view - completed/cancelled appointments
        const historyContainer = document.getElementById('patientHistoryContainer');
        if (historyContainer) {
          const past = appts.filter(a => a.status === 'Completed' || a.status === 'Cancelled' || a.status === 'Rejected');
          if (past.length === 0) {
            historyContainer.innerHTML = '<p style="padding:20px; text-align:center; color:#666;">No completed or past appointments found yet.</p>';
          } else {
            let h = '<table style="width:100%; border-collapse:collapse;"><thead><tr><th style="text-align:left; padding:12px; border-bottom:2px solid #e6edf8; font-size:13px;">Doctor</th><th style="text-align:left; padding:12px; border-bottom:2px solid #e6edf8; font-size:13px;">Date</th><th style="text-align:left; padding:12px; border-bottom:2px solid #e6edf8; font-size:13px;">Status</th><th style="text-align:left; padding:12px; border-bottom:2px solid #e6edf8; font-size:13px;">Hospital</th></tr></thead><tbody>';
            past.forEach(a => {
              const statusColor = a.status === 'Completed' ? 'color:#27ae60' : 'color:#e74c3c';
              h += '<tr><td style="padding:12px; border-bottom:1px solid #f0f4fe;"><strong>' + (a.doctor_name || 'N/A') + '</strong></td>' +
                '<td style="padding:12px; border-bottom:1px solid #f0f4fe;">' + (a.appointment_date || '') + '</td>' +
                '<td style="padding:12px; border-bottom:1px solid #f0f4fe;"><span style="font-weight:600; ' + statusColor + ';">' + a.status + '</span></td>' +
                '<td style="padding:12px; border-bottom:1px solid #f0f4fe;">' + (a.hospital || 'N/A') + '</td></tr>';
            });
            h += '</tbody></table>';
            historyContainer.innerHTML = h;
          }
        }
      });

      // Populate profile form
      fetch('http://127.0.0.1:8000/api/profile/', { headers })
      .then(r => r.json())
      .then(p => {
        if (document.getElementById('editPatName')) document.getElementById('editPatName').value = p.name || '';
        if (document.getElementById('editPatEmail')) document.getElementById('editPatEmail').value = p.email || '';
        if (document.getElementById('editPatPhone')) document.getElementById('editPatPhone').value = p.phone || '';
        if (document.getElementById('editPatAge')) document.getElementById('editPatAge').value = p.age || '';
        if (document.getElementById('editPatAddress')) document.getElementById('editPatAddress').value = p.address || '';
      });
    }

    // ===== SIDEBAR SUB-VIEWS NAVIGATION =====
    const navItems = document.querySelectorAll('.sidebar .nav-item[data-view]');
    const views = document.querySelectorAll('.dashboard-view');
    navItems.forEach(item => {
      item.addEventListener('click', () => {
        const target = item.getAttribute('data-view');
        navItems.forEach(n => n.classList.remove('active'));
        item.classList.add('active');
        views.forEach(v => {
          if (v.id === 'view-' + target) {
            v.style.display = 'block';
          } else {
            v.style.display = 'none';
          }
        });
        // Lazy-load data for sub-views
        if (target !== 'dashboard') { populatePatientSubViews(); }
      });
    });

    window.savePatientProfile = function() {
      const token = localStorage.getItem('token');
      const name = document.getElementById('editPatName').value;
      const phone = document.getElementById('editPatPhone').value;
      const age = document.getElementById('editPatAge').value;
      const address = document.getElementById('editPatAddress').value;

      fetch('http://127.0.0.1:8000/api/profile/', {
        method: 'PATCH',
        headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, phone, age, address })
      })
      .then(res => res.json())
      .then(() => {
        alert('Profile updated successfully!');
        location.reload();
      });
    };

    function fetchDashboardData(role) {
      const token = localStorage.getItem('token');
      if (!token) return;

      // Fetch Profile
      fetch('http://127.0.0.1:8000/api/profile/', {
        headers: { 'Authorization': 'Bearer ' + token }
      })
      .then(res => res.json())
      .then(data => {
        const name = data.name || data.username || 'User';
        const avatarName = name.replace(/ /g, '+');
        document.querySelectorAll('.avatar .name').forEach(el => { el.textContent = name; });
        document.querySelectorAll('.avatar img').forEach(el => {
          el.src = `https://ui-avatars.com/api/?background=2a6bff&color=fff&name=${avatarName}`;
        });
        
        if (role === 'patient') {
           const pNameEls = document.querySelectorAll('.profile-info .p-name');
           if(pNameEls.length) pNameEls[0].textContent = name;
           
           const initialsEl = document.getElementById('profileInitials');
           if (initialsEl) initialsEl.textContent = name.substring(0,2).toUpperCase();
           
           const nameEl = document.getElementById('profileName');
           if (nameEl) nameEl.textContent = name;
           
           const emailEl = document.getElementById('profileEmail');
           if (emailEl) emailEl.textContent = data.email || 'N/A';
           
           const phoneEl = document.getElementById('profilePhone');
           if (phoneEl) phoneEl.textContent = data.phone || 'N/A';
           
           const addressEl = document.getElementById('profileAddress');
           if (addressEl) addressEl.textContent = data.address || 'N/A';
           
           const ageEl = document.getElementById('profileAge');
           if (ageEl) ageEl.textContent = data.age || 'N/A';
           
           const welcomeText = document.getElementById('patientWelcome');
           if (welcomeText) welcomeText.textContent = `· welcome back, ${name}`;
        } else if (role === 'doctor') {
           const welcomeText = document.getElementById('doctorWelcome');
           if (welcomeText) welcomeText.textContent = `· welcome back, ${name}`;
        } else if (role === 'admin') {
           const welcomeText = document.getElementById('adminWelcome');
           if (welcomeText) welcomeText.textContent = `· welcome back, ${name}`;
        }
      });
      
      // Fetch Dashboard Stats
      fetch('http://127.0.0.1:8000/api/dashboard/stats/', {
        headers: { 'Authorization': 'Bearer ' + token }
      })
      .then(res => res.json())
      .then(data => {
         const el = id => document.getElementById(id);
         if (role === 'patient') {
            if(el('patUpcoming')) el('patUpcoming').textContent = data.upcoming || 0;
            if(el('patPending')) el('patPending').textContent = data.pending || 0;
            if(el('patCompleted')) el('patCompleted').textContent = data.completed || 0;
            if(el('patDoctorsSeen')) el('patDoctorsSeen').textContent = data.doctors_seen || 0;
            if(el('patSubUpcoming')) el('patSubUpcoming').textContent = data.next_appt_str || '';
            if(el('patSubPending')) el('patSubPending').textContent = (data.pending > 0 ? 'Awaiting approval' : 'All clear');
            if(el('patSubCompleted')) el('patSubCompleted').textContent = 'History updated';
            if(el('patSubDoctorsSeen')) el('patSubDoctorsSeen').textContent = 'Network';
            if(el('patBadgeAppt')) el('patBadgeAppt').textContent = (data.upcoming || 0) + (data.pending || 0);
         } else if (role === 'doctor') {
            if(el('docTodayApp')) el('docTodayApp').textContent = data.today_appts || 0;
            if(el('docTotalPatients')) el('docTotalPatients').textContent = data.total_patients || 0;
            if(el('docPendingApp')) el('docPendingApp').textContent = data.pending_approvals || 0;
            if(el('docRating')) el('docRating').textContent = (data.rating || 0);
            if(el('docSubToday')) el('docSubToday').textContent = data.today_appts + ' scheduled today';
            if(el('docSubTotal')) el('docSubTotal').textContent = 'Total distinct patients';
            if(el('docSubPending')) el('docSubPending').textContent = (data.pending_approvals > 0 ? 'Action required' : 'All clear');
            
            if(el('docSubRating')) el('docSubRating').textContent = 'Based on ' + (data.review_count || 0) + ' reviews';
            if(el('docBadgeAppt')) el('docBadgeAppt').textContent = data.today_appts || 0;

         } else if (role === 'admin') {
            if(el('adminTodayApp')) el('adminTodayApp').textContent = data.today_appts || 0;
            if(el('adminTotalDoc')) el('adminTotalDoc').textContent = data.total_doctors || 0;
            if(el('adminTotalPat')) el('adminTotalPat').textContent = data.total_patients || 0;
            if(el('adminPending')) el('adminPending').textContent = data.pending_approvals || 0;
            if(el('adminSubToday')) el('adminSubToday').textContent = 'Across network';
            if(el('adminSubDoc')) el('adminSubDoc').textContent = data.total_doctors + ' registered';
            if(el('adminSubPat')) el('adminSubPat').textContent = data.total_patients + ' registered';
            if(el('adminSubPending')) el('adminSubPending').textContent = (data.pending_approvals > 0 ? 'Action required' : 'All clear');
            if(el('adminBadgeDoc')) el('adminBadgeDoc').textContent = data.total_doctors || 0;
            if(el('adminBadgePat')) el('adminBadgePat').textContent = data.total_patients || 0;
            if(el('adminBadgeAppt')) el('adminBadgeAppt').textContent = data.total_appointments || 0;
            if (data.chart_data) {
                const labels = [];
                for(let i=6; i>=0; i--) {
                    let d = new Date();
                    d.setDate(d.getDate() - i);
                    labels.push(d.toLocaleDateString('en-US', {weekday: 'short'}));
                }
                initAdminChart(labels, data.chart_data);
            }
            // Fetch Doctor Management List
            fetch('http://127.0.0.1:8000/api/doctors/', {
                headers: { 'Authorization': 'Bearer ' + token }
            })
            .then(r => r.json())
            .then(docs => {
                const tbody = document.querySelector('.table tbody');
                if(tbody) {
                    let h = '';
                    docs.forEach(d => {
                        const statusClass = d.status === 'Suspended' ? 'inactive' : 'active';
                        const actionIcon = d.status === 'Suspended' ? 'fa-play-circle' : 'fa-pause-circle';
                        const newStatus = d.status === 'Suspended' ? 'Active' : 'Suspended';
                        h += `<tr>
                            <td><strong>${d.name}</strong></td>
                            <td>${d.department_name||'General'}</td>
                            <td>${d.hospital||'N/A'}</td>
                            <td>${d.patient_count || 0}</td>
                            <td><span class="status-badge ${statusClass}">${d.status || 'Active'}</span></td>
                            <td>
                                <span class="action-btn suspend" onclick="toggleDoctorStatus(${d.doctor_id}, '${newStatus}')" title="${newStatus}"><i class="fas ${actionIcon}"></i></span>
                            </td>
                        </tr>`;
                    });
                    tbody.innerHTML = h;
                }
            });
         }
      });

      // Fetch Appointments
      fetch(`http://127.0.0.1:8000/api/appointments/`, {
        headers: { 'Authorization': 'Bearer ' + token }
      })
      .then(res => res.json())
      .then(appts => {
         let html = '';
         let recentPatientsMap = {};
         let recentPatientsHtml = '';
         
         appts.forEach(a => {
            const badgeClass = a.status === 'Completed' ? 'completed' : (a.status === 'Pending' ? 'pending' : (a.status === 'Cancelled' ? 'cancelled' : 'confirmed'));
            let actionHtml = '';
            if (role === 'patient' && (a.status === 'Pending' || a.status === 'Approved')) {
                actionHtml = `<span class="action-btn cancel" onclick="updateStatus(${a.appointment_id}, 'Cancelled')"><i class="fas fa-times-circle"></i></span>`;
            } else if (role === 'doctor' && a.status === 'Pending') {
                actionHtml = `<span class="action-btn approve" onclick="updateStatus(${a.appointment_id}, 'Approved')"><i class="fas fa-check-circle"></i></span>
                              <span class="action-btn reject" onclick="updateStatus(${a.appointment_id}, 'Rejected')"><i class="fas fa-times-circle"></i></span>`;
            } else if (role === 'doctor' && a.status === 'Approved') {
                actionHtml = `<span class="action-btn complete" onclick="updateStatus(${a.appointment_id}, 'Completed')"><i class="fas fa-check-double"></i></span>`;
            }
            
            const initials = role === 'patient' ? a.doctor_name.substring(0,2).toUpperCase() : a.patient_name.substring(0,2).toUpperCase();
            const name = role === 'patient' ? a.doctor_name : a.patient_name;
            const detail1 = role === 'patient' ? a.department_name : 'Patient';
            const detail2 = a.appointment_date + ' ' + (a.appointment_time || '');
            
            html += `<div class="appointment-item">
                        <div class="appointment-avatar">${initials}</div>
                        <div class="appointment-info">
                            <div class="name">${name} · ${detail1}</div>
                            <div class="detail"><i class="fas fa-calendar-day"></i> ${detail2}</div>
                        </div>
                        <span class="status-badge ${badgeClass}">${a.status}</span>
                        ${actionHtml}
                     </div>`;
                     
            if (role === 'doctor' && !recentPatientsMap[a.patient_name]) {
                recentPatientsMap[a.patient_name] = true;
                recentPatientsHtml += `<div class="appointment-item" style="border-bottom:1px solid #eef4fe; padding:10px 0;">
                    <div class="appointment-avatar" style="width:36px;height:36px;font-size:12px;">${initials}</div>
                    <div class="appointment-info">
                        <div class="name" style="font-size:14px;">${name}</div>
                        <div class="detail">Last visit: ${a.appointment_date}</div>
                    </div>
                </div>`;
            }
         });
         
         if (role === 'patient' && document.getElementById('patientAppointmentsContainer')) {
            document.getElementById('patientAppointmentsContainer').innerHTML = html || '<p style="padding:15px;">No appointments found.</p>';
            
            // Build calendar map
            window.appointmentsMap = {};
            appts.forEach(a => {
                if (a.appointment_date) {
                    const d = new Date(a.appointment_date);
                    // Only map if current month/year matches, or just map by day if we assume simple view
                    const day = d.getDate();
                    if (!window.appointmentsMap[day]) window.appointmentsMap[day] = 0;
                    window.appointmentsMap[day]++;
                }
            });
            if (typeof renderPatientCalendar === 'function' && typeof pCalYear !== 'undefined') {
                renderPatientCalendar(pCalYear, pCalMonth);
            }
            
         } else if (role === 'doctor') {
            if (document.getElementById('doctorAppointmentsContainer')) {
                document.getElementById('doctorAppointmentsContainer').innerHTML = html || '<p style="padding:15px;">No appointments found.</p>';
            }
            if (document.getElementById('doctorRecentPatientsContainer')) {
                document.getElementById('doctorRecentPatientsContainer').innerHTML = recentPatientsHtml || '<p style="padding:15px;">No recent patients.</p>';
            }
            if (document.getElementById('doctorWeeklyScheduleContainer')) {
                const dayCounts = {0:0, 1:0, 2:0, 3:0, 4:0, 5:0, 6:0};
                appts.forEach(a => {
                    if (a.appointment_date && a.status === 'Approved') {
                        const d = new Date(a.appointment_date);
                        const now = new Date();
                        const diffTime = d - now;
                        const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
                        if (diffDays >= 0 && diffDays <= 7) {
                            dayCounts[d.getDay()]++;
                        }
                    }
                });
                const days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
                let scheduleHtml = '';
                for(let i=1; i<=6; i++) { // Mon-Sat
                    scheduleHtml += `<div class="day-card"><div class="day">${days[i]}</div><div class="time">9:00-5:00</div><div class="slot-count">${dayCounts[i]} appts</div></div>`;
                }
                document.getElementById('doctorWeeklyScheduleContainer').innerHTML = scheduleHtml;
            }
         } else if (role === 'admin' && document.getElementById('adminAppointmentsContainer')) {
            const adminAppts = appts;
            let adminHtml = '';
            adminAppts.forEach(a => {
                const badgeClass = a.status === 'Completed' ? 'completed' : (a.status === 'Pending' ? 'pending' : (a.status === 'Cancelled' ? 'cancelled' : 'confirmed'));
                adminHtml += `<div class="appointment-item">
                            <div class="appointment-avatar">${a.patient_name.substring(0,2).toUpperCase()}</div>
                            <div class="appointment-info">
                                <div class="name">${a.patient_name} <i class="fas fa-arrow-right" style="font-size:10px;color:#a0b2c6;margin:0 5px;"></i> ${a.doctor_name}</div>
                                <div class="detail"><i class="fas fa-calendar-day"></i> ${a.appointment_date}</div>
                            </div>
                            <span class="status-badge ${badgeClass}">${a.status}</span>
                         </div>`;
            });
            document.getElementById('adminAppointmentsContainer').innerHTML = adminHtml || '<p style="padding:15px;">No appointments found.</p>';
         }
      });

      
      // Fetch Departments for patient dropdown
      if (role === 'patient') {
         fetch('http://127.0.0.1:8000/api/departments/', {
            headers: { 'Authorization': 'Bearer ' + token }
         })
         .then(res => res.json())
         .then(depts => {
            const selectEl = document.getElementById('docDept');
            if(selectEl) {
                let html = '<option value="">Specialization</option>';
                depts.forEach(d => {
                    html += `<option value="${d.department_name}">${d.department_name}</option>`;
                });
                selectEl.innerHTML = html;
            }
         });
      }

      // Fetch Doctors if patient
      if (role === 'patient') {
         const loadDoctors = () => {
             const searchQ = document.getElementById('docSearch') ? document.getElementById('docSearch').value : '';
             const deptQ = document.getElementById('docDept') ? document.getElementById('docDept').value : '';
             fetch(`http://127.0.0.1:8000/api/doctors/?search=${encodeURIComponent(searchQ)}&department=${encodeURIComponent(deptQ)}`, {
               headers: { 'Authorization': 'Bearer ' + token }
             })
             .then(res => res.json())
             .then(docs => {
                let html = '';
                docs.forEach(d => {
                   const initials = d.name ? d.name.substring(0,2).toUpperCase() : 'DR';
                   html += `<div class="doctor-card">
                              <div class="doc-head">
                                 <div class="doc-avatar">${initials}</div>
                                 <div>
                                    <div class="doc-name">${d.name}</div>
                                    <div class="doc-spec">${d.department_name || 'General'}</div>
                                 </div>
                              </div>
                              <div class="doc-details">
                                 <span><i class="fas fa-hospital"></i> ${d.hospital || 'N/A'} · ${d.experience || 0} yrs</span>
                                 <span><i class="fas fa-map-pin"></i> Online/Offline</span>
                              </div>
                              <div class="doc-footer">
                                 <span class="fee">₹${d.fees || 0} / visit</span>
                                 <span class="btn-book" onclick="bookAppointment(${d.doctor_id})"><i class="fas fa-calendar-plus"></i> Book</span>
                              </div>
                            </div>`;
                });
                if(document.getElementById('patientDoctorsContainer')) {
                   document.getElementById('patientDoctorsContainer').innerHTML = html || '<p style="padding:15px;">No doctors found matching your criteria.</p>';
                }
             });
         };
         
         loadDoctors();
         
         const docSearchEl = document.getElementById('docSearch');
         const docDeptEl = document.getElementById('docDept');
         if(docSearchEl) docSearchEl.addEventListener('keyup', loadDoctors);
         if(docDeptEl) docDeptEl.addEventListener('change', loadDoctors);
      }
    }

    // Global Functions for Appointments
    window.toggleDoctorStatus = function(id, newStatus) {
       const token = localStorage.getItem('token');
       fetch(`http://127.0.0.1:8000/api/doctors/${id}/status/`, {
          method: 'PATCH',
          headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' },
          body: JSON.stringify({ status: newStatus })
       })
       .then(r => r.json())
       .then(() => { fetchDashboardData('admin'); });
    };

    window.updateStatus = function(id, status) {
       const token = localStorage.getItem('token');
       fetch(`http://127.0.0.1:8000/api/appointments/${id}/status/`, {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + token },
          body: JSON.stringify({ status })
       }).then(res => {
          if(res.ok) {
             fetchDashboardData(localStorage.getItem('role'));
          } else {
             alert('Failed to update status');
          }
       });
    };

    window.bookAppointment = function(doctorId) {
       const token = localStorage.getItem('token');
       const date = prompt("Enter appointment date (YYYY-MM-DD):", new Date().toISOString().split('T')[0]);
       if(!date) return;
       const time = prompt("Enter appointment time (HH:MM):", "10:00");
       if(!time) return;
       
       fetch('http://127.0.0.1:8000/api/appointments/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + token },
          body: JSON.stringify({ doctor_id: doctorId, date, time })
       }).then(res => res.json()).then(data => {
          if(data.appointment_id) {
             alert('Appointment booked successfully!');
             fetchDashboardData('patient');
          } else {
             alert('Failed to book appointment.');
          }
       });
    };

    // ---------- LOGOUT ----------
    window.logout = function() { localStorage.removeItem('token'); localStorage.removeItem('role'); localStorage.removeItem('user_name'); window.location.href = '../login/login.html'; };

    // ---------- PATIENT CALENDAR ----------
    window.appointmentsMap = {};

    function renderPatientCalendar(year, month) {
      if (!pCalGrid) return;
      const firstDay = new Date(year, month, 1).getDay();
      const daysInMonth = new Date(year, month + 1, 0).getDate();
      const daysInPrev = new Date(year, month, 0).getDate();
      const today = new Date();
      const todayDate = today.getDate();
      const todayMonth = today.getMonth();
      const todayYear = today.getFullYear();

      let html = '';
      const headers = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
      headers.forEach(h => { html += `<div class="cal-header">${h}</div>`; });

      for (let i = firstDay - 1; i >= 0; i--) {
        html += `<div class="cal-day other-month">${daysInPrev - i}</div>`;
      }
      for (let d = 1; d <= daysInMonth; d++) {
        let cls = 'cal-day';
        const isToday = (d === todayDate && month === todayMonth && year === todayYear);
        const hasApp = appointmentsMap[d] !== undefined && appointmentsMap[d] > 0;
        if (isToday) cls += ' today';
        if (hasApp) cls += ' has-appointment';
        html += `<div class="${cls}">${d}</div>`;
      }
      const total = firstDay + daysInMonth;
      const rem = (7 - (total % 7)) % 7;
      for (let i = 1; i <= rem; i++) {
        html += `<div class="cal-day other-month">${i}</div>`;
      }
      pCalGrid.innerHTML = html;
      pCalLabel.textContent = `${['January','February','March','April','May','June','July','August','September','October','November','December'][month]} ${year}`;
    }

    function initPatientCalendar() {
      if (!pCalToggle) return;
      pCalToggle.addEventListener('click', function(e) {
        e.preventDefault();
        const isOpen = pCalWrapper.classList.toggle('open');
        this.innerHTML = isOpen ? 'Hide Calendar <i class="fas fa-chevron-up"></i>' : 'View Calendar <i class="fas fa-chevron-down"></i>';
        if (isOpen) renderPatientCalendar(pCalYear, pCalMonth);
      });

      if (pCalPrev) {
        pCalPrev.addEventListener('click', function() {
          if (pCalMonth === 0) { pCalMonth = 11; pCalYear--; } else { pCalMonth--; }
          renderPatientCalendar(pCalYear, pCalMonth);
        });
      }
      if (pCalNext) {
        pCalNext.addEventListener('click', function() {
          if (pCalMonth === 11) { pCalMonth = 0; pCalYear++; } else { pCalMonth++; }
          renderPatientCalendar(pCalYear, pCalMonth);
        });
      }
      renderPatientCalendar(pCalYear, pCalMonth);
    }

    // ---------- ADMIN CHART ----------
    function initAdminChart(labels_array, data_array) {
      const canvas = document.getElementById('adminChart');
      if (!canvas) return;
      if (adminChartInstance) {
        adminChartInstance.destroy();
        adminChartInstance = null;
      }
      const ctx = canvas.getContext('2d');
      const gradient = ctx.createLinearGradient(0, 0, 0, 180);
      gradient.addColorStop(0, 'rgba(42, 107, 255, 0.25)');
      gradient.addColorStop(1, 'rgba(42, 107, 255, 0.0)');

      adminChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
          labels: labels_array,
          datasets: [{
            label: 'Appointments',
            data: data_array,
            backgroundColor: gradient,
            borderColor: '#2a6bff',
            borderWidth: 3,
            pointBackgroundColor: '#2a6bff',
            pointBorderColor: '#ffffff',
            pointBorderWidth: 2,
            pointRadius: 4,
            pointHoverRadius: 7,
            fill: true,
            tension: 0.4
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              backgroundColor: 'rgba(255,255,255,0.9)',
              titleColor: '#0a1a3a',
              bodyColor: '#2d405c',
              borderColor: '#e6edf8',
              borderWidth: 1,
              cornerRadius: 10,
              callbacks: {
                label: function(ctx) { return ctx.parsed.y + ' appointments'; }
              }
            }
          },
          scales: {
            y: { beginAtZero: true, grid: { color: 'rgba(0,0,0,0.04)' } },
            x: { grid: { display: false } }
          }
        }
      });
    }

    // ---------- VITALS MANAGEMENT ----------
    window.openVitalsModal = function() {
      const modal = document.getElementById('vitalsModal');
      if (modal) modal.style.display = 'flex';
    };

    window.closeVitalsModal = function() {
      const modal = document.getElementById('vitalsModal');
      if (modal) modal.style.display = 'none';
    };

    window.saveVitals = function() {
      const token = localStorage.getItem('token');
      const bp = document.getElementById('inputBP') ? document.getElementById('inputBP').value : '120/80';
      const pulse = document.getElementById('inputPulse') ? document.getElementById('inputPulse').value : '72';
      const sugar = document.getElementById('inputSugar') ? document.getElementById('inputSugar').value : '98';
      const temp = document.getElementById('inputTemp') ? document.getElementById('inputTemp').value : '98.6';
      const weight = document.getElementById('inputWeight') ? document.getElementById('inputWeight').value : '68.5';
      const spo2 = document.getElementById('inputSpO2') ? document.getElementById('inputSpO2').value : '99';

      fetch('http://127.0.0.1:8000/api/vitals/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer ' + token
        },
        body: JSON.stringify({
          blood_pressure: bp,
          pulse: parseInt(pulse),
          blood_sugar: parseInt(sugar),
          temperature: parseFloat(temp),
          weight: parseFloat(weight),
          spo2: parseInt(spo2)
        })
      })
      .then(res => res.json())
      .then(data => {
        alert('✅ Health Vitals logged successfully!');
        closeVitalsModal();
        fetchVitals();
      })
      .catch(err => alert('Failed to log vitals. Ensure server is active.'));
    };

    window.fetchVitals = function() {
      const token = localStorage.getItem('token');
      if (!token) return;

      fetch('http://127.0.0.1:8000/api/vitals/', {
        headers: { 'Authorization': 'Bearer ' + token }
      })
      .then(res => res.json())
      .then(vital => {
        if (vital) {
          if (document.getElementById('vitalBP')) document.getElementById('vitalBP').textContent = vital.blood_pressure || '120/80';
          if (document.getElementById('vitalPulse')) document.getElementById('vitalPulse').textContent = vital.pulse || 72;
          if (document.getElementById('vitalSugar')) document.getElementById('vitalSugar').textContent = vital.blood_sugar || 98;
          if (document.getElementById('vitalTemp')) document.getElementById('vitalTemp').textContent = vital.temperature || 98.6;
          if (document.getElementById('vitalWeight')) document.getElementById('vitalWeight').textContent = vital.weight || 68.5;
          if (document.getElementById('vitalSpO2')) document.getElementById('vitalSpO2').textContent = vital.spo2 || 99;
        }
      });
    };

    // ---------- RESCHEDULE APPOINTMENT ----------
    window.rescheduleAppointment = function(apptId) {
      const token = localStorage.getItem('token');
      const date = prompt("Enter new appointment date (YYYY-MM-DD):", new Date().toISOString().split('T')[0]);
      if(!date) return;
      const time = prompt("Enter new appointment time (HH:MM):", "10:00 AM");
      if(!time) return;

      fetch(`http://127.0.0.1:8000/api/appointments/${apptId}/reschedule/`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer ' + token
        },
        body: JSON.stringify({ date, time })
      })
      .then(res => res.json())
      .then(data => {
        alert('✅ Appointment rescheduled successfully!');
        fetchDashboardData('patient');
      });
    };

    // ---------- INIT ----------
    if(localStorage.getItem('token') && localStorage.getItem('role') === 'patient') { 
      if(patientDash) patientDash.classList.add('active'); 
      initPatientCalendar(); 
      fetchDashboardData('patient'); 
      fetchVitals();
    } else { 
      window.location.href = '../login/login.html'; 
    }

    let resizeTimer;
    window.addEventListener('resize', function() {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(() => {
        if (adminChartInstance) {
          adminChartInstance.resize();
        }
      }, 200);
    });

  })();
