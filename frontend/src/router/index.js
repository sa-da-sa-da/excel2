import { createRouter, createWebHistory } from 'vue-router'
import AdminLayout from '../views/admin/Layout.vue'
import StudentLayout from '../views/student/Layout.vue'
import AdminDashboard from '../views/admin/Dashboard.vue'
import AdminUsers from '../views/admin/Users.vue'
import AdminTemplates from '../views/admin/Templates.vue'
import AdminAssignments from '../views/admin/Assignments.vue'
import AdminReports from '../views/admin/Reports.vue'
import AdminReportDetail from '../views/admin/ReportDetail.vue'
import AdminScoringPoints from '../views/admin/ScoringPoints.vue'
import AdminBulkUpload from '../views/admin/BulkUpload.vue'  // 添加导入
import StudentDashboard from '../views/student/Dashboard.vue'
import StudentAssignments from '../views/student/Assignments.vue'
import StudentReports from '../views/student/Reports.vue'
import StudentReportDetail from '../views/student/ReportDetail.vue'
import Login from '../views/Login.vue'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login
  },
  {
    path: '/admin',
    name: 'Admin',
    component: AdminLayout,
    children: [
      {
        path: '',
        name: 'AdminDashboard',
        component: AdminDashboard
      },
      {
        path: 'users',
        name: 'AdminUsers',
        component: AdminUsers
      },
      {
        path: 'users/bulk-upload',  // 添加批量上传路由
        name: 'AdminBulkUpload',
        component: AdminBulkUpload
      },
      {
        path: 'templates',
        name: 'AdminTemplates',
        component: AdminTemplates
      },
      {
        path: 'scoring-points/:id',
        name: 'AdminScoringPoints',
        component: AdminScoringPoints,
        props: true
      },
      {
        path: 'assignments',
        name: 'AdminAssignments',
        component: AdminAssignments
      },
      {
        path: 'reports',
        name: 'AdminReports',
        component: AdminReports
      },
      {
        path: 'reports/:id',
        name: 'AdminReportDetail',
        component: AdminReportDetail,
        props: true
      }
    ]
  },
  {
    path: '/student',
    name: 'Student',
    component: StudentLayout,
    children: [
      {
        path: '',
        name: 'StudentDashboard',
        component: StudentDashboard
      },
      {
        path: 'assignments',
        name: 'StudentAssignments',
        component: StudentAssignments
      },
      {
        path: 'reports',
        name: 'StudentReports',
        component: StudentReports
      },
      {
        path: 'reports/:id',
        name: 'StudentReportDetail',
        component: StudentReportDetail,
        props: true
      }
    ]
  },
  // 重定向到登录页
  {
    path: '/',
    redirect: '/login'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 检查是否有token
  const token = localStorage.getItem('token')
  
  // 如果要去登录页，直接放行
  if (to.name === 'Login') {
    next()
    return
  }
  
  // 如果没有token，重定向到登录页
  if (!token) {
    next('/login')
    return
  }
  
  // 如果有token，放行
  next()
})

export default router