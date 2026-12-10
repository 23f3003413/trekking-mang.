import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import AdminDashboard from '../views/admin/AdminDashboard.vue'
import ManageTreks from '../views/admin/ManageTreks.vue'
import ManageStaff from '../views/admin/ManageStaff.vue'
import ManageUsers from '../views/admin/ManageUsers.vue'
import ManageBooking from '../views/admin/ManageBooking.vue'
import ManageStatistics from '../views/admin/ManageStatistics.vue'
import StaffDashboard from '../views/staff/StaffDashboard.vue'
import StaffManageTreks from '../views/staff/ManageTreks.vue'
import Participants from '../views/staff/Participants.vue'
import TrekkerDashboard from '../views/trekker/TrekkerDashboard.vue'
import BrowseTreks from '../views/trekker/BrowseTreks.vue'
import MyBookings from '../views/trekker/MyBookings.vue'
import MyProfile from '../views/trekker/MyProfile.vue'
import EditProfile from '../views/trekker/EditProfile.vue'
import StaffProfile from '../views/staff/StaffProfile.vue'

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
    path: '/register',
    name: 'Register',
    component: Register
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
    path: '/staff/profile',
    name: 'StaffProfile',
    component: StaffProfile
  },
  {
    path: '/staff/treks/:id/participants',
    name: 'StaffParticipants',
    component: Participants
  },
  {
    path: '/trekker',
    name: 'TrekkerDashboard',
    component: TrekkerDashboard
  },
  {
    path: '/trekker/treks',
    name: 'BrowseTreks',
    component: BrowseTreks
  },
  {
    path: '/trekker/bookings',
    name: 'MyBookings',
    component: MyBookings
  },
  {
    path: '/trekker/profile',
    name: 'MyProfile',
    component: MyProfile
  },
  {
    path: '/trekker/profile/edit',
    name: 'EditProfile',
    component: EditProfile
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router