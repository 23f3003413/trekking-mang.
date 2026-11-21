import { createRouter, createWebHistory } from 'vue-router'
import AdminDashboard from '../views/admin/AdminDashboard.vue'
import ManageTreks from '../views/admin/ManageTreks.vue'
import ManageStaff from '../views/admin/ManageStaff.vue'
import ManageUsers from '../views/admin/ManageUsers.vue'
import ManageBooking from '../views/admin/ManageBooking.vue'
import ManageStatistics from '../views/admin/ManageStatistics.vue'

const routes = [
  {
    path: '/',
    redirect: '/admin'
  },
  {
    path: '/admin',
    name: 'AdminDashboard',
    component: AdminDashboard
  },
  {
    path: '/admin/treks',
    name: 'ManageTreks',
    component: ManageTreks
  },
    {
    path: '/admin/staff',
    name: 'ManageStaff',
    component: ManageStaff
  },
    {
    path: '/admin/users',
    name: 'ManageUsers',
    component: ManageUsers
  },
  {
    path: '/admin/bookings',
    name: 'ManageBooking',
    component: ManageBooking
  },
  {
    path: '/admin/statistics',
    name: 'ManageStatistics',
    component: ManageStatistics
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router