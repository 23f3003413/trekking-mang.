import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import AdminDashboard from '../views/admin/AdminDashboard.vue'
import ManageTreks from '../views/admin/ManageTreks.vue'
import ManageStaff from '../views/admin/ManageStaff.vue'
import ManageUsers from '../views/admin/ManageUsers.vue'
import ManageBooking from '../views/admin/ManageBooking.vue'
import ManageStatistics from '../views/admin/ManageStatistics.vue'
import StaffDashboard from '../views/staff/StaffDashboard.vue'
import StaffManageTreks from '../views/staff/ManageTreks.vue'
import Participants from '../views/staff/Participants.vue'

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: Login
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
  },
  {
    path: '/staff',
    name: 'StaffDashboard',
    component: StaffDashboard
  },
  {
    path: '/staff/treks',
    name: 'StaffManageTreks',
    component: StaffManageTreks
  },
  {
    path: '/staff/treks/:id/participants',
    name: 'StaffParticipants',
    component: Participants
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router